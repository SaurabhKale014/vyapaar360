from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .serializers import LoginSerializer


class LoginView(APIView):

    authentication_classes = []

    permission_classes = []

    def post(self, request):

        serializer = LoginSerializer(data=request.data)

        serializer.is_valid(raise_exception=True)

        return Response(
            serializer.validated_data,
            status=status.HTTP_200_OK
        )
    

from django.contrib.auth import get_user_model

from apps.accounts.permissions import IsAdmin

from rest_framework.permissions import IsAuthenticated
User = get_user_model()


class CashierCreateView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsAdmin
    ]

    def post(self, request):

        data = request.data

        email = data.get("email")

        password = data.get("password")

        first_name = data.get("first_name")

        last_name = data.get("last_name")

        phone_number = data.get(
            "phone_number"
        )

        if User.objects.filter(
            email=email
        ).exists():

            return Response(
                {
                    "error": "Email already exists"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        cashier = User.objects.create_user(
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            phone_number=phone_number,
            role="CASHIER"
        )

        return Response(
            {
                "message": "Cashier created successfully",
                "cashier_id": cashier.id
            },
            status=status.HTTP_201_CREATED
        )