WalletWise 💼

A simple, full-stack personal finance tracker to manage spending, savings, and budgets in one place.
Built with React (Vite) + Django REST Framework + PostgreSQL (Neon).

✨ Features
    Auth (JWT-based)
    Onboarding (income, goals, categories)
    Dashboard (expenses, savings, breakdowns)
    Transactions (add / delete / categorize)
    Category budgets (monthly limits)
    Savings tracking
    Profile management
    Responsive UI

🧱 Stack
    Frontend: React, Vite, Recharts
    Backend: Django, DRF
    Auth: JWT (SimpleJWT)
    DB: PostgreSQL (Neon)

📁 Structure
    BACKEND/
    backend/
        users/
        transactions/
        preferences/
        savings/
        categories/
        manage.py

    frontend/
    src/
        components/
        pages/
        utils/

⚙️ Setup
    1. Backend
    cd backend

    # create virtual environment
    python -m venv venv
    source venv/bin/activate      # mac/linux
    venv\Scripts\activate         # windows

    pip install -r requirements.txt

    # create .env
    DATABASE_URL=your_neon_db_url

    python manage.py migrate
    python manage.py runserver

    2. Frontend
    cd frontend
    npm install
    npm run dev

🌱 Seed Data (optional)
    python seed.py

🔌 API (quick view)
    /api/users/signup/
    /api/users/login/
    /api/transactions/
    /api/preferences/

🔐 Env
    DATABASE_URL=your_neon_connection_string

📄 License
    MIT