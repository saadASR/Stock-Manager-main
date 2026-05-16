"""
Admin configuration for employees app.
"""
from django.contrib import admin
from .models import Employee


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    """
    Employee admin configuration.
    """
    list_display = ['get_full_name', 'email', 'position', 'salary', 'hire_date']
    list_filter = ['position', 'hire_date']
    search_fields = ['first_name', 'last_name', 'email']
    ordering = ['-hire_date', 'last_name']
    date_hierarchy = 'hire_date'

    fieldsets = (
        ('Personal Information', {
            'fields': ('first_name', 'last_name', 'email', 'phone_number')
        }),
        ('Employment Details', {
            'fields': ('position', 'salary', 'hire_date')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )