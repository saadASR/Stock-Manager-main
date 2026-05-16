"""
API URL configuration for accounts app.
"""
from django.urls import path
from .api_views import LoginAPIView, LogoutAPIView, UserViewSet, UserListAPIView

urlpatterns = [
    path('auth/login/', LoginAPIView.as_view(), name='api_login'),
    path('auth/logout/', LogoutAPIView.as_view(), name='api_logout'),
    path('users/me/', UserViewSet.as_view(), name='api_user_profile'),
    path('users/', UserListAPIView.as_view(), name='api_users_list'),
]