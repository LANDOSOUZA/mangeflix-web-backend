from django.conf import settings
from django.db import models


class Filme(models.Model):
    """Um filme do catálogo do MangeFlix."""

    titulo = models.CharField(max_length=200)
    sinopse = models.TextField()
    genero = models.CharField(max_length=100)
    ano_lancamento = models.PositiveIntegerField()
    imagem = models.URLField(max_length=500)

    def __str__(self):
        return self.titulo


class Favorito(models.Model):
    """Relaciona um usuário autenticado a um filme que ele favoritou.

    Um mesmo usuário não pode favoritar o mesmo filme duas vezes
    (unique_together), conforme exigido no enunciado da APW.
    """

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="favoritos",
    )
    filme = models.ForeignKey(
        Filme,
        on_delete=models.CASCADE,
        related_name="favoritado_por",
    )
    data_favoritado = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("usuario", "filme")

    def __str__(self):
        return f"{self.usuario} -> {self.filme}"
