from django.urls import path

from .views import PurchaseListCreateView


urlpatterns = [

    path(
        "purchases/",
        PurchaseListCreateView.as_view(),
        name="purchases"
    ),
]