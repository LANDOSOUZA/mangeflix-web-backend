"""
URL configuration for mangeflixweb project.
"""

from django.contrib import admin
from django.urls import include, path
from rest_framework_simplejwt.views import TokenRefreshView

from usuarios.views import LoginView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("filmes.urls")),
    path("api/", include("usuarios.urls")),
    # O enunciado da APW pede POST /api/login/ — a view aceita usuário ou
    # e-mail (a tela pede "Usuário ou e-mail") e devolve access + refresh.
    path("api/login/", LoginView.as_view(), name="login"),
    path("api/login/refresh/", TokenRefreshView.as_view(), name="login_refresh"),
]
