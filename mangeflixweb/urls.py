"""
URL configuration for mangeflixweb project.
"""

from django.contrib import admin
from django.urls import include, path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("filmes.urls")),
    path("api/", include("usuarios.urls")),
    # O enunciado da APW pede POST /api/login/ — usamos a view padrão do
    # Simple JWT (recebe username/password, devolve access + refresh).
    path("api/login/", TokenObtainPairView.as_view(), name="login"),
    path("api/login/refresh/", TokenRefreshView.as_view(), name="login_refresh"),
]
