"""
Serializers for inventory API.
"""
from rest_framework import serializers
from .models import StockMovement


class StockMovementSerializer(serializers.ModelSerializer):
    """
    Serializer for stock movements.
    """
    product_name = serializers.CharField(source='product.name', read_only=True)
    performed_by_username = serializers.CharField(source='performed_by.username', read_only=True)

    class Meta:
        model = StockMovement
        fields = [
            'id', 'product', 'product_name', 'quantity', 'movement_type',
            'date', 'performed_by', 'performed_by_username', 'notes'
        ]
        read_only_fields = ['date', 'performed_by']