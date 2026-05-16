"""
Admin configuration for inventory app.
"""
from django.contrib import admin
from .models import StockMovement


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    """
    Stock movement admin configuration.
    """
    list_display = ['product', 'quantity', 'movement_type', 'performed_by', 'date']
    list_filter = ['movement_type', 'date']
    search_fields = ['product__name', 'performed_by__username']
    ordering = ['-date']
    date_hierarchy = 'date'
    readonly_fields = ['date']

    fieldsets = (
        ('Movement Details', {
            'fields': ('product', 'quantity', 'movement_type', 'notes')
        }),
        ('Metadata', {
            'fields': ('performed_by', 'date'),
            'classes': ('collapse',)
        }),
    )