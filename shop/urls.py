from django.urls import path

from . import views

app_name = "shop"

urlpatterns = [
    # Каталог
    path("", views.product_list, name="product_list"),
    path(
        "category/<slug:category_slug>/",
        views.product_list,
        name="product_list_by_category",
    ),
    # Корзина
    path("cart/", views.cart_detail, name="cart_detail"),
    path("cart/add/<int:product_id>/", views.cart_add, name="cart_add"),
    path("cart/remove/<int:product_id>/", views.cart_remove, name="cart_remove"),
    # Заказ
    path("order/create/", views.order_create, name="order_create"),
    # Деталь товара — самый общий маршрут, поэтому идёт последним.
    path("<slug:slug>/", views.product_detail, name="product_detail"),
]
