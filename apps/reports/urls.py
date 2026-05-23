from django.urls import path

from .views import SalesSummaryView, TopSellingProductsView, LowStockProductsView, DailySalesReportView, CustomerPurchaseHistoryView, DashboardStatsView


urlpatterns = [

    path("reports/sales-summary/",SalesSummaryView.as_view(),name="sales-summary"),
    path("reports/top-products/",TopSellingProductsView.as_view(),name="top-products"),
    path("reports/low-stock/",LowStockProductsView.as_view(),name="low-stock"),
    path("reports/daily-sales/",DailySalesReportView.as_view(),name="daily-sales"),
    path("reports/customer-history/<int:customer_id>/",CustomerPurchaseHistoryView.as_view(),name="customer-purchase-history"),
    path("reports/dashboard-stats/",DashboardStatsView.as_view(),name="dashboard-stats"),


]