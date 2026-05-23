from rest_framework import serializers

from .models import Purchase
from apps.inventory.models import (
    Inventory,
    InventoryLog
)


class PurchaseSerializer(serializers.ModelSerializer):

    class Meta:
        model = Purchase
        fields = "__all__"
        read_only_fields = (
            "created_by",
            "total_amount"
        )

    def create(self, validated_data):

        user = self.context["request"].user

        quantity = validated_data["quantity"]

        purchase_price = validated_data["purchase_price"]

        total_amount = quantity * purchase_price

        purchase = Purchase.objects.create(
            created_by=user,
            total_amount=total_amount,
            **validated_data
        )

        inventory, created = Inventory.objects.get_or_create(
            product=purchase.product
        )

        inventory.quantity += quantity

        inventory.save()

        InventoryLog.objects.create(
            product=purchase.product,
            change_type="PURCHASE",
            quantity=quantity,
            created_by=user,
            remarks=f"Purchase #{purchase.id}"
        )

        return purchase