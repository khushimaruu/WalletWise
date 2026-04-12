import os
import sys
import django
import random
from datetime import datetime, timedelta

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.db import connection

USER_EMAIL = 'khushiamaru@gmail.com'

CATEGORIES = {
    'Housing': 30000,
    'Groceries': 15000,
    'Dining Out': 6000,
    'Travel': 10000,
    'Entertainment': 5000,
    'Shopping': 8000
}

def seed_data():
    print(f"--- Seeding Database for {USER_EMAIL} ---")
    
    with connection.cursor() as cursor:
        # 1. Fetch user
        cursor.execute("SELECT id FROM users_user WHERE email = %s", [USER_EMAIL])
        row = cursor.fetchone()
        if not row:
            print(f"Error: User {USER_EMAIL} not found!")
            sys.exit(1)
        user_id = row[0]
        
        # 2. Cleanup old dummy data for this user
        print("Cleaning up old data...")
        cursor.execute("DELETE FROM transactions_transaction WHERE CustID_id = %s", [user_id])
        cursor.execute("DELETE FROM preferences_categorylimit WHERE CustID_id = %s", [user_id])
        cursor.execute("DELETE FROM categories_usercategory WHERE CustID_id = %s", [user_id])
        cursor.execute("DELETE FROM preferences_userpreferences WHERE CustID_id = %s", [user_id])
        cursor.execute("DELETE FROM savings_savingstracking WHERE CustID_id = %s", [user_id])
        
        # 3. Insert Base Preferences
        print("Setting up preferences...")
        cursor.execute("""
            INSERT INTO preferences_userpreferences 
            (CustID_id, MonthlyIncome, AnnualIncome, OverallSpendingLimit, OverallSavingGoal) 
            VALUES (%s, 150000, 1800000, 80000, 500000)
        """, [user_id])
        
        # 4. Insert Savings Goal
        cursor.execute("""
            INSERT INTO savings_savingstracking 
            (CustID_id, GoalAmount, CurrentSaved, TargetDate) 
            VALUES (%s, 500000, 250000, CURRENT_DATE + INTERVAL '1 year')
        """, [user_id])
        
        # 5. Insert Categories & Limits
        print("Setting up categories and limits...")
        cat_ids = {}
        for cat_name, limit in CATEGORIES.items():
            # Ensure category exists master
            cursor.execute("""
                INSERT INTO categories_category (CategoryName) 
                VALUES (%s) ON CONFLICT (CategoryName) DO NOTHING
            """, [cat_name])
            
            cursor.execute("SELECT CategoryID FROM categories_category WHERE CategoryName = %s", [cat_name])
            cat_id = cursor.fetchone()[0]
            cat_ids[cat_name] = cat_id
            
            # Map to user
            cursor.execute("""
                INSERT INTO categories_usercategory (CustID_id, CategoryID_id) 
                VALUES (%s, %s)
            """, [user_id, cat_id])
            
            # Set Limit
            cursor.execute("""
                INSERT INTO preferences_categorylimit (CustID_id, CategoryID_id, MonthlyLimit) 
                VALUES (%s, %s, %s)
            """, [user_id, cat_id, limit])
            
        # 6. Generate 8 months of transactions
        print("Generating transactions spread over 8 months...")
        today = datetime.now().date()
        
        # We will generate 0-3 random transactions per day for 240 days
        total_tx = 0
        for i in range(240):
            current_date = today - timedelta(days=i)
            
            # 6a. Salary on the 1st of every month
            if current_date.day == 1:
                cursor.execute("""
                    INSERT INTO transactions_transaction 
                    (CustID_id, CategoryID_id, NameOfSpend, TransactionType, Amount, Date, Notes) 
                    VALUES (%s, NULL, 'HyperCorp Salary', 'Credit', 150000, %s, 'Monthly Salary')
                """, [user_id, current_date])
                total_tx += 1
                
            # rent on the 5th
            if current_date.day == 5:
                cursor.execute("""
                    INSERT INTO transactions_transaction 
                    (CustID_id, CategoryID_id, NameOfSpend, TransactionType, Amount, Date, Notes) 
                    VALUES (%s, %s, 'Skyline Apartments', 'Debit', 28000, %s, 'Rent Payment')
                """, [user_id, cat_ids['Housing'], current_date])
                total_tx += 1
            
            # Generate random scatter
            num_tx = random.randint(0, 2)
            for _ in range(num_tx):
                cat_name = random.choice(list(CATEGORIES.keys()))
                n_id = cat_ids[cat_name]
                
                amount_ranges = {
                    'Housing': (1000, 3000),  # utility bills
                    'Groceries': (400, 2500),
                    'Dining Out': (800, 2000), # we want this to hit 6000 limit quickly in current month
                    'Travel': (1000, 4000),
                    'Entertainment': (500, 1500),
                    'Shopping': (1000, 3500)
                }
                
                names = {
                    'Housing': ['Electricity Bill', 'Water Bill', 'Internet', 'Maintenance'],
                    'Groceries': ['Whole Foods', 'Reliance Fresh', 'Local Market', 'BigBasket'],
                    'Dining Out': ['Starbucks', 'KFC', 'Dinner with friends', 'UberEats', 'Zomato'],
                    'Travel': ['Uber', 'Metro Pass', 'Gas Station', 'Flight Booking'],
                    'Entertainment': ['Netflix', 'Spotify', 'Movie Theater', 'Gaming'],
                    'Shopping': ['Amazon', 'Myntra', 'Zara', 'H&M']
                }
                
                amt = random.uniform(*amount_ranges[cat_name])
                name = random.choice(names[cat_name])
                
                cursor.execute("""
                    INSERT INTO transactions_transaction 
                    (CustID_id, CategoryID_id, NameOfSpend, TransactionType, Amount, Date, Notes) 
                    VALUES (%s, %s, %s, 'Debit', %s, %s, '')
                """, [user_id, n_id, name, amt, current_date])
                total_tx += 1
                
        # Make absolutely sure Dining Out in the current month exceeds limit (6000) for testing features
        print("Injecting intentional limit overflow for 'Dining Out' this month...")
        cursor.execute("""
            INSERT INTO transactions_transaction 
            (CustID_id, CategoryID_id, NameOfSpend, TransactionType, Amount, Date, Notes) 
            VALUES (%s, %s, 'Fancy Steakhouse', 'Debit', 4500, %s, 'Intentional limit overflow')
        """, [user_id, cat_ids['Dining Out'], today])
        
        cursor.execute("""
            INSERT INTO transactions_transaction 
            (CustID_id, CategoryID_id, NameOfSpend, TransactionType, Amount, Date, Notes) 
            VALUES (%s, %s, 'Expensive Brunch', 'Debit', 3200, %s, 'Intentional limit overflow')
        """, [user_id, cat_ids['Dining Out'], today - timedelta(days=2)])
        total_tx += 2

    print(f"Success! {total_tx} transactions seeded seamlessly.")

if __name__ == '__main__':
    seed_data()
