from django.urls import path

from .views import PaymentCreateView,PhonePeQRAPIView


urlpatterns = [

    path("payments/",PaymentCreateView.as_view(),name="payments"),
    path("invoices/upi-qr/<int:invoice_id>/",PhonePeQRAPIView.as_view(),name="invoice-upi-qr"),
]