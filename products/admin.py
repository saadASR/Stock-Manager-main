"""
Admin configuration for products app.
"""
from django.contrib import admin
from .models import Product, Category, ProductHistory


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """
    Category admin configuration.
    """
    list_display = ['name', 'created_at']
    search_fields = ['name']
    ordering = ['name']


class ProductHistoryInline(admin.TabularInline):
    """
    Inline for product history.
    """
    model = ProductHistory
    extra = 0
    readonly_fields = ['quantity', 'previous_quantity', 'change', 'timestamp', 'changed_by']
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """
    Product admin configuration.
    """
    list_display = ['name', 'category', 'quantity', 'price', 'supplier', 'created_at']
    list_filter = ['category', 'created_at']
    search_fields = ['name', 'supplier', 'description']
    ordering = ['name']
    inlines = [ProductHistoryInline]

    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'category')
        }),
        ('Inventory', {
            'fields': ('quantity', 'price', 'supplier')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ProductHistory)
class ProductHistoryAdmin(admin.ModelAdmin):
    """
    Product history admin configuration.
    """
    list_display = ['product', 'previous_quantity', 'change', 'quantity', 'changed_by', 'timestamp']
    list_filter = ['timestamp']
    search_fields = ['product__name']
    ordering = ['-timestamp']
    date_hierarchy = 'timestamp'
    readonly_fields = ['product', 'previous_quantity', 'change', 'quantity', 'changed_by', 'timestamp']

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False