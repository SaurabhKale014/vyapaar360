from django.urls import path

from .views import InvoiceCreateView, InvoiceDetailView


urlpatterns = [

    path(
        "invoices/",
        InvoiceCreateView.as_view(),
        name="invoices"
    ),
    path("invoices/<int:invoice_id>/",InvoiceDetailView.as_view(),name="invoice-detail"
),
]