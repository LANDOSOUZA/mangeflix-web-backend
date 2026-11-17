from django.urls import path

from .views import FavoritoDestroyView, FavoritoListCreateView, FilmeDetailView, FilmeListView

urlpatterns = [
    path("filmes/", FilmeListView.as_view(), name="filme_list"),
    path("filmes/<int:pk>/", FilmeDetailView.as_view(), name="filme_detail"),
    path("favoritos/", FavoritoListCreateView.as_view(), name="favorito_list_create"),
    path("favoritos/<int:pk>/", FavoritoDestroyView.as_view(), name="favorito_destroy"),
]
