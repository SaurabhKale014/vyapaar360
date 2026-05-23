from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):

    def has_permission(
        self,
        request,
        view
    ):

        return (
            request.user.role == "ADMIN"
        )


class IsCashier(BasePermission):

    def has_permission(
        self,
        request,
        view
    ):

        return (
            request.user.role == "CASHIER"
        )

class IsAdminOrCashier(
    BasePermission
):

    def has_permission(
        self,
        request,
        view
    ):

        return (
            request.user.role in [
                "ADMIN",
                "CASHIER"
            ]
        )