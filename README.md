# 🛍️ Онлайн-магазин на Django

Учебный проект «Интернет-магазин» из методички — реализован на **современном стеке 2026 года**.
Пользователь смотрит каталог, фильтрует по категориям, добавляет товары в корзину и оформляет заказ.

> Та же задача, что в `Django_Store.docx`, но с актуальными инструментами и более «боевой» структурой.

---

## 🧰 Стек

| Что | Версия | Зачем |
|-----|--------|-------|
| **Python** | 3.14 | актуальная версия |
| **Django** | 6.0 | последний стабильный релиз (поддерживает Python 3.14) |
| **uv** | 0.11 | быстрый менеджер пакетов и окружений (вместо `pip` + `venv`) |
| **django-environ** | — | настройки и секреты через `.env` (12‑factor) |
| **Pillow** | — | изображения товаров (`ImageField`) |
| **WhiteNoise** | — | раздача статики в продакшене |
| **python-slugify** | — | транслитерация кириллицы в slug (`Наушники` → `naushniki`) |
| **pytest + pytest-django** | — | тесты |
| **ruff** | — | линтер и форматтер |

---

## 🚀 Быстрый старт

Нужен только установленный [`uv`](https://docs.astral.sh/uv/). Если его нет:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Дальше:

```bash
# 1. Установить зависимости (uv сам создаст .venv с нужным Python)
uv sync

# 2. Создать .env из примера (обязательно: иначе DEBUG=False и нужен свой SECRET_KEY)
cp .env.example .env

# 3. Применить миграции
uv run python manage.py migrate

# 4. Наполнить базу демо-товарами
uv run python manage.py seed

# 5. Создать администратора для админки
uv run python manage.py createsuperuser

# 6. Запустить сервер
uv run python manage.py runserver
```

Открыть:
- Магазин — http://127.0.0.1:8000/
- Админка — http://127.0.0.1:8000/admin/

---

## 🧪 Тесты и линтер

```bash
uv run pytest            # 7 тестов: модели, корзина, оформление заказа
uv run ruff check .      # линтер
uv run ruff format .     # автоформатирование
```

---

## 🗂️ Структура

```
django-store/
├── config/                 # настройки проекта
│   ├── settings.py         # читает .env через django-environ
│   └── urls.py             # admin + shop + раздача media в DEBUG
├── shop/                   # единственное приложение
│   ├── models.py           # Category, Product, Order, OrderItem
│   ├── cart.py             # корзина в сессии
│   ├── views.py            # каталог, корзина, оформление заказа
│   ├── forms.py            # CartAddProductForm, OrderCreateForm
│   ├── urls.py             # маршруты (app_name="shop")
│   ├── admin.py            # настроенная админка + inline позиций заказа
│   ├── context_processors.py  # корзина во всех шаблонах (счётчик в шапке)
│   └── management/commands/seed.py  # демо-данные
├── templates/              # base.html + shop/ cart/ orders/
├── static/css/styles.css   # аккуратный CSS без фреймворков
├── pyproject.toml          # зависимости (uv) + конфиг ruff/pytest
└── .env.example            # шаблон переменных окружения
```

---

## ✨ Что сделано «по-современному» (и чем отличается от методички)

| В методичке | Здесь | Почему так лучше |
|-------------|-------|------------------|
| `pip install` + `requirements.txt` | **`uv` + `pyproject.toml` + `uv.lock`** | быстрее, воспроизводимо, один инструмент |
| `SECRET_KEY` прямо в `settings.py` | **`.env` через django-environ** | секреты не в коде, легко менять окружения |
| проект `shop_project` | пакет **`config`** | имя не привязано к приложению — общепринято |
| только модель `Order` | **`Order` + `OrderItem`** со статусом (`TextChoices`) | заказ без позиций бесполезен — теперь он реально хранит, что куплено |
| slug руками в админке | **авто-slug** в `save()` + транслитерация кириллицы | работает и для русских названий, и для seed |
| `STATICFILES_STORAGE` | **`STORAGES`** (Django 4.2+) | старые настройки удалены в Django 5.1 |
| форма «как есть» | **`{{ field.as_field_group }}`** (Django 5.0+) | меньше шаблонного кода, ошибки и подсказки из коробки |
| без пагинации | пагинация + тег **`{% querystring %}`** (Django 5.1+) | сохраняет фильтры при листании страниц |
| — | картинки товаров, `messages`, индексы в БД, типизация, тесты, ruff | ближе к реальному проекту |

Фронтенд намеренно простой: **обычный HTML + формы**, без HTMX и JS-фреймворков.

### 🎨 Дизайн и картинки
- Оформление в стиле редакционного «бутика»: тёплая кремовая палитра, акцент-терракота,
  дисплейный шрифт **Playfair Display** + текстовый **Manrope** (оба с кириллицей).
  Всё на чистом CSS (`static/css/styles.css`) — карточки с обрезкой фото, ховеры,
  плавное появление, адаптив. Никакого JS.
- Картинки товаров — прямые ссылки на **Unsplash** в поле `Product.image_url`
  (заполняется командой `seed`). Свойство `Product.image_src` отдаёт загруженный
  файл `image`, а если его нет — внешнюю ссылку. Так можно и грузить файлы, и брать URL.

---

## 🛣️ Соответствие шагам задания

1. **Проект и приложение** → `config/` + приложение `shop` (зарегистрировано в `INSTALLED_APPS`).
2. **Модели** → `Category`, `Product` (+ админка с `prepopulated_fields`, `list_display`, `list_filter`, `list_editable`).
3. **Views и шаблоны** → `product_list` (с фильтром по категории) и `product_detail`.
4. **URL** → `product_list`, `product_list_by_category`, `product_detail`; `shop.urls` подключён в `config/urls.py`.
5. **Корзина** → `shop/cart.py` (сессия) + `cart_add` / `cart_remove` + маршруты.
6. **Заказ** → модель `Order` (+ `OrderItem`) и `OrderCreateForm`; рабочее оформление с сохранением позиций.

---

## 📦 Подготовка к продакшену (кратко)

- Сгенерировать ключ: `uv run python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"` и положить в `.env`.
- В `.env`: `DJANGO_DEBUG=False`, задать `DJANGO_ALLOWED_HOSTS`.
- `uv run python manage.py collectstatic` — соберёт статику, дальше её отдаёт WhiteNoise.
- Запуск через ASGI/WSGI-сервер (например, gunicorn/uvicorn).
- Для долгоживущего проекта можно взять **Django 5.2 LTS** (поддержка до ~2028); здесь выбран последний стабильный 6.0 ради совместимости с Python 3.14.
