"""
Serializers for employees API.
"""
from rest_framework import serializers
from employees.models import Employee


class EmployeeSerializer(serializers.ModelSerializer):
    """
    Serializer for employees.
    """
    full_name = serializers.CharField(source='get_full_name', read_only=True)
    years_of_service = serializers.IntegerField(read_only=True)

    class Meta:
        model = Employee
        fields = [
            'id', 'first_name', 'last_name', 'full_name', 'email',
            'phone_number', 'position', 'salary', 'hire_date',
            'years_of_service', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']