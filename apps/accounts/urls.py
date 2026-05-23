from django.urls import path

from .views import LoginView,CashierCreateView


urlpatterns = [
    path("login/",LoginView.as_view(),name="login"),
    path("cashiers/",CashierCreateView.as_view(),name="cashier-create"),
]