"""
Product and category models.
"""
from django.db import models
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from django.conf import settings


class Category(models.Model):
    """
    Product category model.
    """
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return self.name


class Product(models.Model):
    """
    Product model for inventory management.
    """
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='products'
    )
    quantity = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Current stock quantity"
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text="Product price"
    )
    supplier = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Product'
        verbose_name_plural = 'Products'
        ordering = ['name']

    def __str__(self):
        return self.name

    @property
    def is_low_stock(self):
        from django.conf import settings
        threshold = getattr(settings, 'LOW_STOCK_THRESHOLD', 5)
        return self.quantity < threshold

    @property
    def stock_status(self):
        if self.quantity == 0:
            return 'Out of Stock'
        elif self.is_low_stock:
            return 'Low Stock'
        return 'In Stock'

    def clean(self):
        if self.quantity < 0:
            raise ValidationError({'quantity': 'Quantity cannot be negative'})


class ProductHistory(models.Model):
    """
    Track changes to product quantity over time.
    """
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='history'
    )
    quantity = models.IntegerField()
    previous_quantity = models.IntegerField()
    change = models.IntegerField()
    timestamp = models.DateTimeField(auto_now_add=True)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    class Meta:
        verbose_name = 'Product History'
        verbose_name_plural = 'Product History'
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.product.name}: {self.previous_quantity} -> {self.quantity}"