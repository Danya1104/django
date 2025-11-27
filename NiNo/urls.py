"""URL configuration for NiNo project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/

"""

from django.contrib import admin
from django.urls import path, include

# Корневой urls проекта: подключаем urls приложения NiNo под префиксом /api/.
urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("NiNo.urls")),  # все API-ручки начинаются с /api/
]
