from rest_framework import generics, permissions

from .models import Favorito, Filme
from .serializers import FavoritoSerializer, FilmeSerializer


class FilmeListView(generics.ListAPIView):
    """GET /api/filmes/ — lista o catálogo completo."""

    queryset = Filme.objects.all().order_by("titulo")
    serializer_class = FilmeSerializer


class FilmeDetailView(generics.RetrieveAPIView):
    """GET /api/filmes/{id}/ — detalhe de um filme."""

    queryset = Filme.objects.all()
    serializer_class = FilmeSerializer


class FavoritoListCreateView(generics.ListCreateAPIView):
    """GET /api/favoritos/ e POST /api/favoritos/.

    Exige autenticação (herdado do DEFAULT_PERMISSION_CLASSES) e sempre
    filtra/cria pelo usuário autenticado — nunca confia em um ID de
    usuário vindo do frontend, conforme pedido no enunciado.
    """

    serializer_class = FavoritoSerializer

    def get_queryset(self):
        return Favorito.objects.filter(usuario=self.request.user).order_by(
            "-data_favoritado"
        )


class FavoritoDestroyView(generics.DestroyAPIView):
    """DELETE /api/favoritos/{id}/ — remove um favorito do próprio usuário."""

    serializer_class = FavoritoSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Um usuário só pode apagar os próprios favoritos.
        return Favorito.objects.filter(usuario=self.request.user)
