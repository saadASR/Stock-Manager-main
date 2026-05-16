"""
API views for inventory app.
"""
from rest_framework import viewsets, permissions
from .models import StockMovement
from .serializers import StockMovementSerializer


class IsManagerOrReadOnly(permissions.BasePermission):
    """
    Allow read access to all, but write access only to managers.
    """
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.is_manager


class StockMovementViewSet(viewsets.ModelViewSet):
    """
    API endpoint for stock movements.
    """
    queryset = StockMovement.objects.all()
    serializer_class = StockMovementSerializer
    permission_classes = [permissions.IsAuthenticated, IsManagerOrReadOnly]

    def get_queryset(self):
        queryset = StockMovement.objects.select_related('product', 'performed_by').all()

        product_id = self.request.query_params.get('product')
        if product_id:
            queryset = queryset.filter(product_id=product_id)

        movement_type = self.request.query_params.get('movement_type')
        if movement_type:
            queryset = queryset.filter(movement_type=movement_type)

        return queryset

    def perform_create(self, serializer):
        serializer.save(performed_by=self.request.user)