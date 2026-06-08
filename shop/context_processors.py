from .cart import Cart


def cart(request):
    """Делает корзину доступной во всех шаблонах (для счётчика в шапке)."""
    return {"cart": Cart(request)}
