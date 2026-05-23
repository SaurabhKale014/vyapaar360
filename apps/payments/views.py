from django.db import connection
from django.db import transaction

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

class PaymentCreateView(APIView):

    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request):

        invoice_id = request.data.get(
            "invoice"
        )

        payment_method = request.data.get(
            "payment_method"
        )

        with connection.cursor() as cursor:

            # Check invoice
            cursor.execute(
                """
                SELECT
                    id,
                    total_amount,
                    payment_status
                FROM invoices_invoice
                WHERE id = %s
                """,
                [invoice_id]
            )

            invoice = cursor.fetchone()

            if not invoice:
                return Response(
                    {
                        "error": "Invoice not found"
                    },
                    status=status.HTTP_404_NOT_FOUND
                )

            total_amount = invoice[1]

            payment_status = invoice[2]

            if payment_status == "PAID":
                return Response(
                    {
                        "error": "Invoice already paid"
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Create payment
            cursor.execute(
                """
                INSERT INTO payments_payment (
                    invoice_id,
                    amount,
                    payment_method,
                    paid_at
                )
                VALUES (%s, %s, %s, NOW())
                """,
                [
                    invoice_id,
                    total_amount,
                    payment_method
                ]
            )

            payment_id = cursor.lastrowid

            # Update invoice status
            cursor.execute(
                """
                UPDATE invoices_invoice
                SET payment_status = %s
                WHERE id = %s
                """,
                [
                    "PAID",
                    invoice_id
                ]
            )

        return Response(
            {
                "message": "Payment successful",
                "payment_id": payment_id,
                "invoice_id": invoice_id,
                "amount_paid": total_amount
            },
            status=status.HTTP_201_CREATED
        )




# views.py

import qrcode
from io import BytesIO
from django.http import HttpResponse
from rest_framework.views import APIView


class PhonePeQRAPIView(APIView):
    def get(self, request, invoice_id):

        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    id,
                    total_amount
                FROM invoices_invoice
                WHERE id = %s
                """,
                [invoice_id]
            )

            invoice = cursor.fetchone()

            if not invoice:
                return Response(
                    {
                        "error": "Invoice not found"
                    },
                    status=status.HTTP_404_NOT_FOUND
                )

        # Your UPI details
        upi_id = "8983414740@ybl"
        name = "Test Payment"
        amount = invoice[1]  # Use invoice total amount

        # Standard UPI Intent URL
        # Any UPI app (PhonePe/GPay/Paytm/BHIM) can open this
        upi_url = (
            f"upi://pay?"
            f"pa={upi_id}"
            f"&pn={name}"
            f"&am={amount}"
            f"&cu=INR"
        )

        # Generate QR
        qr = qrcode.QRCode(box_size=10, border=2)
        qr.add_data(upi_url)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")

        # Convert image to response
        buffer = BytesIO()
        img.save(buffer, format="PNG")

        return HttpResponse(
            buffer.getvalue(),
            content_type="image/png"
        )