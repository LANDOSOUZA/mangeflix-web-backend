from rest_framework import generics, permissions

from .catalogo import sincronizar_filmes
from .models import Favorito, Filme
from .serializers import FavoritoSerializer, FilmeSerializer


class FilmeListView(generics.ListAPIView):
    """GET /api/filmes/ — lista o catálogo, vindo do JSON do professor.

    Antes de listar, sincroniza o banco com o JSON de filmes do professor
    (no máximo a cada poucos minutos). Os filmes ficam no banco porque os
    favoritos precisam apontar para um filme com id.
    """

    serializer_class = FilmeSerializer

    def get_queryset(self):
        sincronizar_filmes()
        return Filme.objects.all().order_by("titulo")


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
