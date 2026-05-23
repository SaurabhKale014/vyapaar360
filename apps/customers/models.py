from django.db import models


class Customer(models.Model):

    first_name = models.CharField(
        max_length=100
    )

    last_name = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    phone_number = models.CharField(
        max_length=15,
        unique=True
    )

    email = models.EmailField(
        null=True,
        blank=True
    )

    address = models.TextField(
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
        return self.first_name