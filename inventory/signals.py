"""
Signals for inventory app to track stock changes.
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from products.models import ProductHistory
from .models import StockMovement


@receiver(post_save, sender=StockMovement)
def update_product_stock_history(sender, instance, created, **kwargs):
    """
    Update product quantity and create history when stock movement is created.
    """
    if created:
        product = instance.product

        ProductHistory.objects.create(
            product=product,
            quantity=product.quantity,
            previous_quantity=product.quantity,
            change=instance.quantity,
            changed_by=instance.performed_by
        )