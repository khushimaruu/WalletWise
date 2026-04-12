from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/users/', include('users.urls')),
    path('api/categories/', include('categories.urls')),
    path('api/preferences/', include('preferences.urls')),
    path('api/transactions/', include('transactions.urls')),
    path('api/savings/', include('savings.urls')),
]
