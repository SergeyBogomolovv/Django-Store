from django.contrib import messages
from django.core.paginator import Paginator
from django.db import transaction
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .cart import Cart
from .forms import CartAddProductForm, OrderCreateForm
from .models import Category, OrderItem, Product

# --- Каталог ----------------------------------------------------------------


def product_list(request: HttpRequest, category_slug: str | None = None) -> HttpResponse:
    category = None
    categories = Category.objects.all()
    products = Product.objects.filter(available=True).select_related("category")

    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)

    paginator = Paginator(products, 8)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "shop/product_list.html",
        {
            "category": category,
            "categories": categories,
            "products": page_obj.object_list,
            "page_obj": page_obj,
        },
    )


def product_detail(request: HttpRequest, slug: str) -> HttpResponse:
    product = get_object_or_404(Product, slug=slug, available=True)
    cart_product_form = CartAddProductForm(initial={"quantity": 1})
    return render(
        request,
        "shop/product_detail.html",
        {"product": product, "cart_product_form": cart_product_form},
    )


# --- Корзина ----------------------------------------------------------------


def cart_detail(request: HttpRequest) -> HttpResponse:
    cart = Cart(request)
    return render(request, "cart/detail.html", {"cart": cart})


@require_POST
def cart_add(request: HttpRequest, product_id: int) -> HttpResponse:
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    form = CartAddProductForm(request.POST)
    if form.is_valid():
        cd = form.cleaned_data
        cart.add(
            product=product,
            quantity=cd["quantity"],
            override_quantity=cd["override"],
        )
        messages.success(request, f"«{product.name}» — корзина обновлена.")
    return redirect("shop:cart_detail")


@require_POST
def cart_remove(request: HttpRequest, product_id: int) -> HttpResponse:
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    messages.info(request, f"«{product.name}» удалён из корзины.")
    return redirect("shop:cart_detail")


# --- Оформление заказа ------------------------------------------------------


def order_create(request: HttpRequest) -> HttpResponse:
    cart = Cart(request)
    if len(cart) == 0:
        messages.warning(request, "Ваша корзина пуста.")
        return redirect("shop:product_list")

    if request.method == "POST":
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                order = form.save()
                OrderItem.objects.bulk_create(
                    OrderItem(
                        order=order,
                        product=item["product"],
                        price=item["price"],
                        quantity=item["quantity"],
                    )
                    for item in cart
                )
            cart.clear()
            messages.success(request, f"Заказ №{order.id} успешно оформлен!")
            return render(request, "orders/created.html", {"order": order})
    else:
        form = OrderCreateForm()

    return render(request, "orders/create.html", {"form": form, "cart": cart})
