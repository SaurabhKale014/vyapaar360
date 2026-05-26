from django.db import connection
from django.db import transaction

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from apps.accounts.permissions import IsAdminOrCashier

class InvoiceListCreateView(APIView):

    permission_classes = [IsAuthenticated, IsAdminOrCashier]

    def get(self, request):

        search = (request.GET.get("search") or "").strip()
        page = max(int(request.GET.get("page", 1)), 1)
        page_size = min(max(int(request.GET.get("page_size", 20)), 1), 100)
        offset = (page - 1) * page_size

        filters = []
        params = []

        if search:
            if search.isdigit():
                filters.append("i.id = %s")
                params.append(int(search))
            else:
                filters.append(
                    """
                    (
                        CONCAT(
                            COALESCE(c.first_name, ''),
                            ' ',
                            COALESCE(c.last_name, '')
                        ) LIKE %s
                        OR c.phone_number LIKE %s
                    )
                    """
                )
                like = f"%{search}%"
                params.extend([like, like])

        where_clause = ""
        if filters:
            where_clause = "WHERE " + " AND ".join(filters)

        with connection.cursor() as cursor:

            cursor.execute(
                f"""
                SELECT COUNT(i.id)
                FROM invoices_invoice i
                LEFT JOIN customers_customer c
                    ON i.customer_id = c.id
                {where_clause}
                """,
                params,
            )
            total_count = cursor.fetchone()[0]

            cursor.execute(
                f"""
                SELECT
                    i.id,
                    i.total_amount,
                    i.payment_status,
                    i.created_at,
                    CONCAT(
                        COALESCE(c.first_name, ''),
                        ' ',
                        COALESCE(c.last_name, '')
                    ) AS customer_name,
                    c.phone_number
                FROM invoices_invoice i
                LEFT JOIN customers_customer c
                    ON i.customer_id = c.id
                {where_clause}
                ORDER BY i.created_at DESC
                LIMIT %s OFFSET %s
                """,
                params + [page_size, offset],
            )

            rows = cursor.fetchall()

        results = []

        for row in rows:
            customer_name = (row[4] or "").strip() or None
            results.append(
                {
                    "invoice_id": row[0],
                    "total_amount": float(row[1]),
                    "payment_status": row[2],
                    "created_at": row[3],
                    "customer": {
                        "name": customer_name,
                        "phone_number": row[5],
                    },
                }
            )

        return Response(
            {
                "count": total_count,
                "page": page,
                "page_size": page_size,
                "results": results,
            }
        )

    @transaction.atomic
    def post(self, request):

        customer_id = request.data.get("customer")

        items = request.data.get("items", [])

        user_id = request.user.id

        if not items:
            return Response(
                {
                    "error": "Items are required"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        subtotal = 0
        tax_amount = 0

        with connection.cursor() as cursor:

            # Create empty invoice first
            cursor.execute(
                """
                INSERT INTO invoices_invoice (
                    customer_id,
                    subtotal,
                    tax_amount,
                    total_amount,
                    payment_status,
                    created_by_id,
                    created_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, NOW())
                """,
                [
                    customer_id,
                    0,
                    0,
                    0,
                    "PENDING",
                    user_id
                ]
            )

            invoice_id = cursor.lastrowid

            for item in items:

                product_id = item.get("product")

                quantity = item.get("quantity")

                # Fetch product details
                cursor.execute(
                    """
                    SELECT
                        name,
                        selling_price,
                        tax_percentage
                    FROM products_product
                    WHERE id = %s
                    """,
                    [product_id]
                )

                product = cursor.fetchone()

                if not product:
                    raise Exception(
                        "Product not found"
                    )

                product_name = product[0]

                unit_price = float(product[1])

                tax_percentage = float(product[2])

                # Fetch inventory
                cursor.execute(
                    """
                    SELECT
                        id,
                        quantity
                    FROM inventory_inventory
                    WHERE product_id = %s
                    """,
                    [product_id]
                )

                inventory = cursor.fetchone()

                if not inventory:
                    raise Exception(
                        f"No inventory for {product_name}"
                    )

                inventory_id = inventory[0]

                available_quantity = inventory[1]

                if available_quantity < quantity:
                    raise Exception(
                        f"Insufficient stock for {product_name}"
                    )

                # Calculations
                item_subtotal = (
                    quantity * unit_price
                )

                item_tax = (
                    item_subtotal *
                    tax_percentage
                ) / 100

                line_total = (
                    item_subtotal + item_tax
                )

                subtotal += item_subtotal

                tax_amount += item_tax

                # Create invoice item
                cursor.execute(
                    """
                    INSERT INTO invoices_invoiceitem (
                        invoice_id,
                        product_id,
                        quantity,
                        unit_price,
                        tax_percentage,
                        line_total
                    )
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    [
                        invoice_id,
                        product_id,
                        quantity,
                        unit_price,
                        tax_percentage,
                        line_total
                    ]
                )

                # Reduce inventory
                new_quantity = (
                    available_quantity - quantity
                )

                cursor.execute(
                    """
                    UPDATE inventory_inventory
                    SET quantity = %s
                    WHERE id = %s
                    """,
                    [
                        new_quantity,
                        inventory_id
                    ]
                )

                # Create inventory log
                cursor.execute(
                    """
                    INSERT INTO inventory_inventorylog (
                        product_id,
                        change_type,
                        quantity,
                        created_by_id,
                        created_at,
                        remarks
                    )
                    VALUES (%s, %s, %s, %s, NOW(), %s)
                    """,
                    [
                        product_id,
                        "SALE",
                        -quantity,
                        user_id,
                        f"Invoice #{invoice_id}"
                    ]
                )

            total_amount = (
                subtotal + tax_amount
            )

            # Update final invoice totals
            cursor.execute(
                """
                UPDATE invoices_invoice
                SET
                    subtotal = %s,
                    tax_amount = %s,
                    total_amount = %s
                WHERE id = %s
                """,
                [
                    subtotal,
                    tax_amount,
                    total_amount,
                    invoice_id
                ]
            )

        return Response(
            {
                "message": "Invoice created successfully",
                "invoice_id": invoice_id,
                "subtotal": subtotal,
                "tax_amount": tax_amount,
                "total_amount": total_amount
            },
            status=status.HTTP_201_CREATED
        )

class InvoiceDetailView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsAdminOrCashier
    ]

    def get(self, request, invoice_id):

        with connection.cursor() as cursor:

            # Invoice details
            cursor.execute(
                """
                SELECT

                    i.id,
                    i.subtotal,
                    i.tax_amount,
                    i.total_amount,
                    i.payment_status,
                    i.created_at,

                    c.first_name,
                    c.last_name,
                    c.phone_number

                FROM invoices_invoice i

                LEFT JOIN customers_customer c
                    ON i.customer_id = c.id

                WHERE i.id = %s
                """,
                [invoice_id]
            )

            invoice = cursor.fetchone()

            if not invoice:

                return Response(
                    {
                        "error": "Invoice not found"
                    },
                    status=404
                )

            # Invoice items
            cursor.execute(
                """
                SELECT

                    p.name,
                    ii.quantity,
                    ii.unit_price,
                    ii.tax_percentage,
                    ii.line_total

                FROM invoices_invoiceitem ii

                INNER JOIN products_product p
                    ON ii.product_id = p.id

                WHERE ii.invoice_id = %s
                """,
                [invoice_id]
            )

            items = cursor.fetchall()

        invoice_items = []

        for item in items:

            invoice_items.append(
                {
                    "product_name": item[0],
                    "quantity": item[1],
                    "unit_price": float(item[2]),
                    "tax_percentage": float(item[3]),
                    "line_total": float(item[4])
                }
            )

        customer_name = None

        if invoice[6]:
            customer_name = (
                f"{invoice[6]} "
                f"{invoice[7] or ''}"
            ).strip()

        return Response(
            {
                "invoice_id": invoice[0],

                "customer": {
                    "name": customer_name,
                    "phone_number": invoice[8]
                },

                "items": invoice_items,

                "subtotal": float(invoice[1]),

                "tax_amount": float(invoice[2]),

                "total_amount": float(invoice[3]),

                "payment_status": invoice[4],

                "created_at": invoice[5]
            }
        )