"""Корневые маршруты проекта.

Подключаем админку и приложение shop. В режиме разработки также раздаём
загруженные медиафайлы (картинки товаров).
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("shop.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
