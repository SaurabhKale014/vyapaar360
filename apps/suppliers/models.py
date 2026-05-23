from django.db import models


class Supplier(models.Model):

    name = models.CharField(
        max_length=255
    )

    email = models.EmailField(
        null=True,
        blank=True
    )

    phone_number = models.CharField(
        max_length=15
    )

    address = models.TextField(
        null=True,
        blank=True
    )

    gst_number = models.CharField(
        max_length=50,
        null=True,
        blank=True
    )

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.name