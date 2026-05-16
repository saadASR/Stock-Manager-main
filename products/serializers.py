"""
Serializers for products API.
"""
from rest_framework import serializers
from .models import Product, Category, ProductHistory


class CategorySerializer(serializers.ModelSerializer):
    """
    Serializer for categories.
    """
    class Meta:
        model = Category
        fields = ['id', 'name', 'description', 'created_at']
        read_only_fields = ['created_at']


class ProductHistorySerializer(serializers.ModelSerializer):
    """
    Serializer for product history.
    """
    changed_by_username = serializers.CharField(source='changed_by.username', read_only=True)

    class Meta:
        model = ProductHistory
        fields = ['id', 'quantity', 'previous_quantity', 'change', 'changed_by', 'changed_by_username', 'timestamp']


class ProductSerializer(serializers.ModelSerializer):
    """
    Serializer for products.
    """
    category_name = serializers.CharField(source='category.name', read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)
    stock_status = serializers.CharField(read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'description', 'category', 'category_name',
            'quantity', 'price', 'supplier', 'is_low_stock', 'stock_status',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class ProductDetailSerializer(serializers.ModelSerializer):
    """
    Detailed serializer for products including history.
    """
    category_name = serializers.CharField(source='category.name', read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)
    stock_status = serializers.CharField(read_only=True)
    history = ProductHistorySerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'description', 'category', 'category_name',
            'quantity', 'price', 'supplier', 'is_low_stock', 'stock_status',
            'created_at', 'updated_at', 'history'
        ]
        read_only_fields = ['created_at', 'updated_at']