"""
URL configuration for inventory app.
"""
from django.urls import path
from . import views
from products.print_views import movements_report

urlpatterns = [
    path('', views.movement_list, name='movement_list'),
    path('create/', views.movement_create, name='movement_create'),
    path('<int:pk>/', views.movement_detail, name='movement_detail'),
    path('product/<int:product_id>/stock-in/', views.quick_stock_in, name='quick_stock_in'),
    path('product/<int:product_id>/stock-out/', views.quick_stock_out, name='quick_stock_out'),
    path('print/', movements_report, name='movements_print'),
]