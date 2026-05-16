"""
API views for products app.
"""
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.conf import settings
from .models import Product, Category, ProductHistory
from .serializers import ProductSerializer, ProductDetailSerializer, CategorySerializer, ProductHistorySerializer


class IsManagerOrReadOnly(permissions.BasePermission):
    """
    Allow read access to all, but write access only to managers.
    """
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.is_manager


class CategoryViewSet(viewsets.ModelViewSet):
    """
    API endpoint for categories.
    """
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticated, IsManagerOrReadOnly]


class ProductViewSet(viewsets.ModelViewSet):
    """
    API endpoint for products.
    """
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticated, IsManagerOrReadOnly]

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ProductDetailSerializer
        return ProductSerializer

    def get_queryset(self):
        queryset = Product.objects.select_related('category').all()

        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category_id=category)

        stock_status = self.request.query_params.get('stock_status')
        threshold = getattr(settings, 'LOW_STOCK_THRESHOLD', 5)

        if stock_status == 'low':
            queryset = queryset.filter(quantity__lt=threshold, quantity__gt=0)
        elif stock_status == 'out':
            queryset = queryset.filter(quantity=0)
        elif stock_status == 'in':
            queryset = queryset.filter(quantity__gte=threshold)

        return queryset

    @action(detail=True, methods=['get'])
    def history(self, request, pk=None):
        """
        Get product stock history.
        """
        product = self.get_object()
        history = product.history.select_related('changed_by').order_by('-timestamp')
        serializer = ProductHistorySerializer(history, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def low_stock(self, request):
        """
        Get products with low stock.
        """
        threshold = getattr(settings, 'LOW_STOCK_THRESHOLD', 5)
        products = Product.objects.filter(quantity__lt=threshold)
        serializer = self.get_serializer(products, many=True)
        return Response(serializer.data)