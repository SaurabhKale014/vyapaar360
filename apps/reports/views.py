from django.db import connection

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

class SalesSummaryView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    COUNT(id) AS total_invoices,

                    COALESCE(
                        SUM(subtotal),
                        0
                    ) AS total_sales,

                    COALESCE(
                        SUM(tax_amount),
                        0
                    ) AS total_tax,

                    COALESCE(
                        SUM(total_amount),
                        0
                    ) AS grand_total

                FROM invoices_invoice
                """
            )

            report = cursor.fetchone()

        return Response(
            {
                "total_invoices": report[0],
                "total_sales": float(report[1]),
                "total_tax": float(report[2]),
                "grand_total": float(report[3])
            }
        )

class TopSellingProductsView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT

                    p.id,
                    p.name,

                    SUM(ii.quantity)
                    AS total_quantity_sold,

                    SUM(ii.line_total)
                    AS total_revenue

                FROM invoices_invoiceitem ii

                INNER JOIN products_product p
                    ON ii.product_id = p.id

                GROUP BY
                    p.id,
                    p.name

                ORDER BY
                    total_quantity_sold DESC
                """
            )

            products = cursor.fetchall()

        data = []

        for product in products:

            data.append(
                {
                    "product_id": product[0],
                    "product_name": product[1],
                    "quantity_sold": product[2],
                    "total_revenue": float(product[3])
                }
            )

        return Response(data)


class LowStockProductsView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        threshold = request.GET.get(
            "threshold",
            10
        )

        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT

                    p.id,
                    p.name,
                    p.sku,

                    i.quantity

                FROM inventory_inventory i

                INNER JOIN products_product p
                    ON i.product_id = p.id

                WHERE i.quantity <= %s

                ORDER BY i.quantity ASC
                """,
                [threshold]
            )

            products = cursor.fetchall()

        data = []

        for product in products:

            data.append(
                {
                    "product_id": product[0],
                    "product_name": product[1],
                    "sku": product[2],
                    "available_quantity": product[3]
                }
            )

        return Response(data)


class DailySalesReportView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT

                    DATE(created_at)
                    AS sales_date,

                    COUNT(id)
                    AS total_invoices,

                    SUM(subtotal)
                    AS total_sales,

                    SUM(tax_amount)
                    AS total_tax,

                    SUM(total_amount)
                    AS grand_total

                FROM invoices_invoice

                GROUP BY DATE(created_at)

                ORDER BY sales_date DESC
                """
            )

            reports = cursor.fetchall()

        data = []

        for report in reports:

            data.append(
                {
                    "date": report[0],
                    "total_invoices": report[1],
                    "total_sales": float(report[2]),
                    "total_tax": float(report[3]),
                    "grand_total": float(report[4])
                }
            )

        return Response(data)
    


class CustomerPurchaseHistoryView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request, customer_id):

        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT

                    i.id AS invoice_id,

                    i.created_at,

                    p.name AS product_name,

                    ii.quantity,

                    ii.unit_price,

                    ii.line_total

                FROM invoices_invoice i

                INNER JOIN invoices_invoiceitem ii
                    ON i.id = ii.invoice_id

                INNER JOIN products_product p
                    ON ii.product_id = p.id

                WHERE i.customer_id = %s

                ORDER BY i.created_at DESC
                """,
                [customer_id]
            )

            purchases = cursor.fetchall()

        data = []

        for purchase in purchases:

            data.append(
                {
                    "invoice_id": purchase[0],
                    "invoice_date": purchase[1],
                    "product_name": purchase[2],
                    "quantity": purchase[3],
                    "unit_price": float(purchase[4]),
                    "line_total": float(purchase[5])
                }
            )

        return Response(data)


class DashboardStatsView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        with connection.cursor() as cursor:

            # Total products
            cursor.execute(
                """
                SELECT COUNT(id)
                FROM products_product
                """
            )

            total_products = cursor.fetchone()[0]

            # Total customers
            cursor.execute(
                """
                SELECT COUNT(id)
                FROM customers_customer
                """
            )

            total_customers = cursor.fetchone()[0]

            # Total invoices
            cursor.execute(
                """
                SELECT COUNT(id)
                FROM invoices_invoice
                """
            )

            total_invoices = cursor.fetchone()[0]

            # Total sales
            cursor.execute(
                """
                SELECT
                    COALESCE(
                        SUM(total_amount),
                        0
                    )
                FROM invoices_invoice
                """
            )

            total_sales = float(
                cursor.fetchone()[0]
            )

            # Low stock products
            cursor.execute(
                """
                SELECT COUNT(id)
                FROM inventory_inventory
                WHERE quantity <= 10
                """
            )

            low_stock_products = cursor.fetchone()[0]

        return Response(
            {
                "total_products": total_products,
                "total_customers": total_customers,
                "total_invoices": total_invoices,
                "total_sales": total_sales,
                "low_stock_products": low_stock_products
            }
        )