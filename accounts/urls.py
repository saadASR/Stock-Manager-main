"""
URL configuration for accounts app.
"""
from django.urls import path
from . import views
from . import user_views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('password/', views.password_change, name='password_change'),
    path('users/', user_views.user_list, name='user_list'),
    path('users/create/', user_views.user_create, name='user_create'),
    path('users/<int:pk>/update/', user_views.user_update, name='user_update'),
    path('users/<int:pk>/delete/', user_views.user_delete, name='user_delete'),
    
]