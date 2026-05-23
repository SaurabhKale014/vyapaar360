from django.urls import path

from .views import (
    InventoryListView,
    InventoryLogListView
)


urlpatterns = [

    path(
        "inventory/",
        InventoryListView.as_view(),
        name="inventory-list"
    ),

    path(
        "inventory/logs/",
        InventoryLogListView.as_view(),
        name="inventory-logs"
    ),
]