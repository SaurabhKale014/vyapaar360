from django.db import models

from apps.products.models import Product
from apps.accounts.models import User


class Inventory(models.Model):

    product = models.OneToOneField(
        Product,
        on_delete=models.CASCADE,
        related_name="inventory"
    )

    quantity = models.PositiveIntegerField(
        default=0
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"{self.product.name} - {self.quantity}"


class InventoryLog(models.Model):

    class ChangeType(models.TextChoices):
        PURCHASE = "PURCHASE", "Purchase"
        SALE = "SALE", "Sale"
        ADJUSTMENT = "ADJUSTMENT", "Adjustment"

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="inventory_logs"
    )

    change_type = models.CharField(
        max_length=20,
        choices=ChangeType.choices
    )

    quantity = models.IntegerField()

    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    remarks = models.TextField(
        null=True,
        blank=True
    )

    def __str__(self):
        return f"{self.product.name} - {self.change_type}"