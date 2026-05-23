from django.urls import path

from .views import (
    CategoryListCreateView,
    ProductListCreateView,
    ProductSearchView
)


urlpatterns = [

    path(
        "categories/",
        CategoryListCreateView.as_view(),
        name="categories"
    ),

    path(
        "products/",
        ProductListCreateView.as_view(),
        name="products"
    ),
    path("products/search/",ProductSearchView.as_view(),name="product-search"),
]