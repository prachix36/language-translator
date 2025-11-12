from django.contrib import admin
from django.urls import path
from . import views

urlpatterns = [
    path('',views.home,name='home'),
    path('login/', views.user_login, name='login'),        # Login page
    path('register/', views.user_register, name='register'), # Register page
    path('logout/', views.user_logout, name='logout'),     # Logout
    path('translate/', views.translate_page, name='translate'),
    path('history/', views.translation_history, name='history'),
    path('profile/', views.profile_page, name='profile'),
    path('delete_account/', views.delete_account, name='delete_account'),

]