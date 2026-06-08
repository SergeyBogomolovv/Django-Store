"""Заполняет базу демонстрационными данными: `python manage.py seed`.

Картинки — прямые ссылки на Unsplash (через CDN images.unsplash.com).
"""

from django.core.management.base import BaseCommand

from shop.models import Category, Product


def img(photo_id: str) -> str:
    """Ссылка на картинку Unsplash нужного размера/качества."""
    return f"https://images.unsplash.com/{photo_id}?auto=format&fit=crop&w=900&q=80"


# (название, описание, цена, на складе, ссылка на фото)
CATEGORIES: dict[str, list[tuple[str, str, str, int, str]]] = {
    "Электроника": [
        (
            "Наушники Sony WH-1000XM5",
            "Беспроводные наушники с активным шумоподавлением и звуком Hi-Res.",
            "29990.00",
            15,
            img("photo-1505740420928-5e560c06d30e"),
        ),
        (
            "Смартфон Samsung Galaxy S24",
            "Флагман с AMOLED-экраном 120 Гц и мощной камерой.",
            "79990.00",
            8,
            img("photo-1511707171634-5f897ff02aa9"),
        ),
        (
            "Ноутбук Apple MacBook Air M3",
            "Лёгкий и тихий ноутбук на чипе Apple M3, до 18 часов работы.",
            "129990.00",
            5,
            img("photo-1517336714731-489689fd1ca8"),
        ),
        (
            "Умные часы Apple Watch SE",
            "Трекинг активности, уведомления и звонки на запястье.",
            "24990.00",
            20,
            img("photo-1546868871-7041f2a55e12"),
        ),
    ],
    "Книги": [
        (
            "Чистый код. Роберт Мартин",
            "Создание, анализ и рефакторинг кода — классика для разработчика.",
            "1490.00",
            40,
            img("photo-1544716278-ca5e3f4abd8c"),
        ),
        (
            "Django для профессионалов",
            "Создание защищённых и масштабируемых веб-приложений на Python.",
            "1290.00",
            25,
            img("photo-1512820790803-83ca734da794"),
        ),
        (
            "Грокаем алгоритмы",
            "Иллюстрированное пособие по алгоритмам для тех, кто только начинает.",
            "990.00",
            30,
            img("photo-1532012197267-da84d127e765"),
        ),
    ],
    "Одежда": [
        (
            "Футболка хлопковая",
            "Базовая футболка унисекс из плотного хлопка плотностью 190 г/м².",
            "990.00",
            100,
            img("photo-1521572163474-6864f9cf17ab"),
        ),
        (
            "Худи с капюшоном",
            "Тёплое худи на мягком флисе с карманом-кенгуру.",
            "2990.00",
            50,
            img("photo-1556821840-3a63f95609a7"),
        ),
        (
            "Кепка-бейсболка",
            "Классическая кепка с регулировкой размера сзади.",
            "790.00",
            60,
            img("photo-1588850561407-ed78c282e89b"),
        ),
    ],
}


class Command(BaseCommand):
    help = "Заполняет базу демонстрационными категориями и товарами."

    def handle(self, *args, **options):
        created = 0
        for category_name, products in CATEGORIES.items():
            category, _ = Category.objects.get_or_create(name=category_name)
            for name, description, price, stock, image_url in products:
                product, was_created = Product.objects.get_or_create(
                    name=name,
                    defaults={
                        "category": category,
                        "description": description,
                        "price": price,
                        "stock": stock,
                        "available": True,
                        "image_url": image_url,
                    },
                )
                created += int(was_created)
                # Идемпотентно обновляем картинку у уже существующих товаров.
                if not was_created and product.image_url != image_url:
                    product.image_url = image_url
                    product.save(update_fields=["image_url"])

        self.stdout.write(
            self.style.SUCCESS(
                f"Готово. Категорий: {Category.objects.count()}, "
                f"товаров: {Product.objects.count()} (новых: {created})."
            )
        )
