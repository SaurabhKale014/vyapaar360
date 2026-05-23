from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Inventory, InventoryLog
from .serializers import (
    InventorySerializer,
    InventoryLogSerializer
)
from apps.accounts.permissions import (
    IsAdmin,
    IsAdminOrCashier
)

class InventoryListView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsAdminOrCashier
    ]

    def get(self, request):

        inventory = Inventory.objects.select_related(
            "product"
        ).all()

        serializer = InventorySerializer(
            inventory,
            many=True
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )



class InventoryLogListView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsAdmin
    ]

    def get(self, request):

        logs = InventoryLog.objects.select_related(
            "product",
            "created_by"
        ).all()

        serializer = InventoryLogSerializer(
            logs,
            many=True
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )