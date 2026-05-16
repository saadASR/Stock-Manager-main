"""
Inventory stock movement models.
"""
from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from products.models import Product


class MovementType(models.TextChoices):
    IN = 'IN', 'Stock In'
    OUT = 'OUT', 'Stock Out'


class StockMovement(models.Model):
    """
    Model for tracking inventory movements.
    """
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='movements'
    )
    quantity = models.IntegerField(help_text="Positive = add, Negative = remove")
    movement_type = models.CharField(max_length=3, choices=MovementType.choices)
    date = models.DateTimeField(auto_now_add=True)
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='movements'
    )
    notes = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Stock Movement'
        verbose_name_plural = 'Stock Movements'
        ordering = ['-date']

    def __str__(self):
        return f"{self.product.name} - {self.get_movement_type_display()} ({self.quantity})"

    def clean(self):
        if self.movement_type == MovementType.OUT:
            if self.product.quantity + self.quantity < 0:
                raise ValidationError(
                    f"Cannot remove {abs(self.quantity)} units. Only {self.product.quantity} units available."
                )

    def save(self, *args, **kwargs):
        if self.product:
            if self.movement_type == MovementType.IN:
                self.product.quantity += self.quantity
            elif self.movement_type == MovementType.OUT:
                if self.product.quantity + self.quantity < 0:
                    raise ValidationError(
                        f"Cannot remove {abs(self.quantity)} units. Only {self.product.quantity} units available."
                    )
                self.product.quantity += self.quantity

            self.product.save()
        super().save(*args, **kwargs)