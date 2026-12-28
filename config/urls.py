from django.contrib import admin
from django.urls import path

from handbook import views

urlpatterns = [
    path("", views.read, name="home"),
    path("notes/<int:pk>/", views.read, name="note"),
    path("search/", views.search, name="search"),
    path("admin/", admin.site.urls),
]
