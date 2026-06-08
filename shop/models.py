from decimal import Decimal

from django.db import models
from django.urls import reverse
from slugify import slugify


def unique_slug(instance, source: str) -> str:
    """Уникальный slug из текста: транслитерация кириллицы + защита от коллизий.

    Пустой результат (например, для названия из одних символов) заменяем на
    "item", а при совпадении добавляем числовой суффикс: futbolka, futbolka-2…
    """
    base = slugify(source) or "item"
    model = type(instance)
    slug = base
    counter = 2
    while model.objects.filter(slug=slug).exclude(pk=instance.pk).exists():
        slug = f"{base}-{counter}"
        counter += 1
    return slug


class Category(models.Model):
    """Категория товаров."""

    name = models.CharField("название", max_length=200, unique=True)
    slug = models.SlugField("слаг", max_length=200, unique=True, blank=True)

    class Meta:
        verbose_name = "категория"
        verbose_name_plural = "категории"
        ordering = ["name"]
        indexes = [models.Index(fields=["slug"])]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        # Автоматически генерируем slug из названия (с транслитерацией кириллицы).
        if not self.slug:
            self.slug = unique_slug(self, self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        return reverse("shop:product_list_by_category", args=[self.slug])


class Product(models.Model):
    """Товар."""

    category = models.ForeignKey(
        Category,
        related_name="products",
        on_delete=models.CASCADE,
        verbose_name="категория",
    )
    name = models.CharField("название", max_length=200)
    slug = models.SlugField("слаг", max_length=200, unique=True, blank=True)
    description = models.TextField("описание", blank=True)
    price = models.DecimalField("цена", max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField("на складе", default=0)
    available = models.BooleanField("доступен", default=True)
    image = models.ImageField("изображение", upload_to="products/%Y/%m/%d", blank=True)
    image_url = models.URLField("ссылка на фото", max_length=500, blank=True)
    created = models.DateTimeField("создан", auto_now_add=True)
    updated = models.DateTimeField("обновлён", auto_now=True)

    class Meta:
        verbose_name = "товар"
        verbose_name_plural = "товары"
        ordering = ["name"]
        indexes = [
            models.Index(fields=["id", "slug"]),
            models.Index(fields=["name"]),
            models.Index(fields=["-created"]),
        ]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        return reverse("shop:product_detail", args=[self.slug])

    @property
    def image_src(self) -> str:
        """URL картинки: загруженный файл в приоритете, иначе внешняя ссылка."""
        if self.image:
            return self.image.url
        return self.image_url


class Order(models.Model):
    """Заказ покупателя."""

    class Status(models.TextChoices):
        CREATED = "created", "Создан"
        PAID = "paid", "Оплачен"
        SHIPPED = "shipped", "Отправлен"
        DELIVERED = "delivered", "Доставлен"
        CANCELLED = "cancelled", "Отменён"

    first_name = models.CharField("имя", max_length=50)
    last_name = models.CharField("фамилия", max_length=50)
    email = models.EmailField("email")
    address = models.CharField("адрес", max_length=250)
    postal_code = models.CharField("индекс", max_length=20)
    city = models.CharField("город", max_length=100)
    status = models.CharField(
        "статус",
        max_length=20,
        choices=Status.choices,
        default=Status.CREATED,
    )
    created = models.DateTimeField("создан", auto_now_add=True)
    updated = models.DateTimeField("обновлён", auto_now=True)

    class Meta:
        verbose_name = "заказ"
        verbose_name_plural = "заказы"
        ordering = ["-created"]
        indexes = [models.Index(fields=["-created"])]

    def __str__(self) -> str:
        return f"Заказ №{self.pk}"

    def get_total_cost(self) -> Decimal:
        return sum((item.get_cost() for item in self.items.all()), Decimal("0"))


class OrderItem(models.Model):
    """Позиция заказа (один товар в заказе со снимком цены)."""

    order = models.ForeignKey(
        Order,
        related_name="items",
        on_delete=models.CASCADE,
        verbose_name="заказ",
    )
    product = models.ForeignKey(
        Product,
        related_name="order_items",
        on_delete=models.PROTECT,  # нельзя удалить товар, который уже заказан
        verbose_name="товар",
    )
    price = models.DecimalField("цена", max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField("количество", default=1)

    class Meta:
        verbose_name = "позиция заказа"
        verbose_name_plural = "позиции заказа"

    def __str__(self) -> str:
        return str(self.pk)

    def get_cost(self) -> Decimal:
        return self.price * self.quantity
