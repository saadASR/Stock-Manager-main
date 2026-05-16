"""
URL configuration for products app.
"""
from django.urls import path
from . import views
from . import print_views

urlpatterns = [
    path('', views.product_list, name='product_list'),
    path('<int:pk>/', views.product_detail, name='product_detail'),
    path('create/', views.product_create, name='product_create'),
    path('<int:pk>/update/', views.product_update, name='product_update'),
    path('<int:pk>/delete/', views.product_delete, name='product_delete'),
    path('print/', print_views.products_report, name='products_print'),
    path('<int:pk>/print/', print_views.product_detail_report, name='product_detail_print'),
    path('categories/', views.category_list, name='category_list'),
    path('categories/create/', views.category_create, name='category_create'),
    path('categories/<int:pk>/', views.category_update, name='category_update'),
    path('categories/<int:pk>/delete/', views.category_delete, name='category_delete'),
    path('categories/print/', print_views.categories_report, name='categories_print'),
]