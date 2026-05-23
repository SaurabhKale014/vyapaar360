from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from apps.accounts.permissions import IsAdmin, IsAdminOrCashier
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Category, Product
from .serializers import (
    CategorySerializer,
    ProductSerializer
)
from rest_framework import status



class CategoryListCreateView(APIView):

    def get_permissions(self):

        if self.request.method == "GET":

            permission_classes = [
                IsAuthenticated,
                IsAdminOrCashier
            ]

        else:

            permission_classes = [
                IsAuthenticated,
                IsAdmin
            ]

        return [
            permission()
            for permission in permission_classes
        ]

    def get(self, request):

        categories = Category.objects.all()

        serializer = CategorySerializer(
            categories,
            many=True
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    def post(self, request):

        serializer = CategorySerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        serializer.save()

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )



class ProductListCreateView(APIView):

    def get_permissions(self):

        if self.request.method == "GET":

            permission_classes = [
                IsAuthenticated,
                IsAdminOrCashier
            ]

        else:

            permission_classes = [
                IsAuthenticated,
                IsAdmin
            ]

        return [
            permission()
            for permission in permission_classes
        ]

    def get(self, request):

        products = Product.objects.all()

        serializer = ProductSerializer(
            products,
            many=True
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    def post(self, request):

        serializer = ProductSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        serializer.save()

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )


from django.db.models import Q
class ProductSearchView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsAdminOrCashier
    ]

    def get(self, request):

        query = request.GET.get(
            "query",
            ""
        )

        products = Product.objects.filter(

            Q(name__icontains=query) |

            Q(barcode__icontains=query) |

            Q(sku__icontains=query)

        ).select_related(
            "category"
        )

        serializer = ProductSerializer(
            products,
            many=True
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )