from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import Purchase
from .serializers import PurchaseSerializer


class PurchaseListCreateView(
    generics.ListCreateAPIView
):

    queryset = Purchase.objects.select_related(
        "supplier",
        "product",
        "created_by"
    ).all()

    serializer_class = PurchaseSerializer

    permission_classes = [IsAuthenticated]