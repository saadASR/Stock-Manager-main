"""
API views for employees app.
"""
from django.db import models
from rest_framework import viewsets, permissions
from employees.models import Employee
from employees.serializers import EmployeeSerializer


class IsManagerOrReadOnly(permissions.BasePermission):
    """
    Allow read access to all, but write access only to managers.
    """
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        if not request.user.is_authenticated:
            return False
        return request.user.is_manager


class EmployeeViewSet(viewsets.ModelViewSet):
    """
    API endpoint for employees.
    """
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer
    permission_classes = [IsManagerOrReadOnly]

    def get_queryset(self):
        queryset = Employee.objects.all()

        position = self.request.query_params.get('position')
        if position:
            queryset = queryset.filter(position__icontains=position)

        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                models.Q(first_name__icontains=search) |
                models.Q(last_name__icontains=search) |
                models.Q(email__icontains=search)
            )

        return queryset