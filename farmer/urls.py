
from django.urls import path
from . import views

urlpatterns = [
    path('profile/', views.profile_view, name='profile'),
    path('farmer-details/', views.farmer_details, name='farmer_details'),
    path('ai-chat/', views.ai_chat_view, name='ai_chat'),
    path('', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('verify-otp/', views.verify_otp_view, name='verify_otp'),
    path('resend-otp/', views.resend_otp_view, name='resend_otp'),
    path('dashboard/', views.user_dashboard, name='dashboard'),
    path('logout/', views.logout_view, name='logout'),
]