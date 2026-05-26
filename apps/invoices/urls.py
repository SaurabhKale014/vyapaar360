from django.urls import path

from .views import InvoiceListCreateView, InvoiceDetailView


urlpatterns = [

    path(
        "invoices/",
        InvoiceListCreateView.as_view(),
        name="invoices"
    ),
    path("invoices/<int:invoice_id>/",InvoiceDetailView.as_view(),name="invoice-detail"
),
]