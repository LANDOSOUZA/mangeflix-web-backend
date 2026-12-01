from rest_framework import serializers

from .models import Favorito, Filme


class FilmeSerializer(serializers.ModelSerializer):
    # Indica se o filme já está nos favoritos do usuário autenticado que
    # fez a requisição — o frontend usa isso para diferenciar visualmente
    # os filmes favoritados dos não favoritados (requisito de UX).
    favoritado = serializers.SerializerMethodField()

    class Meta:
        model = Filme
        fields = [
            "id",
            "titulo",
            "sinopse",
            "genero",
            "ano_lancamento",
            "imagem",
            "duracao",
            "nota",
            "favoritado",
        ]

    def get_favoritado(self, filme):
        usuario = self.context["request"].user
        if not usuario.is_authenticated:
            return False
        return Favorito.objects.filter(usuario=usuario, filme=filme).exists()


class FavoritoSerializer(serializers.ModelSerializer):
    filme_detalhe = FilmeSerializer(source="filme", read_only=True)

    class Meta:
        model = Favorito
        fields = ["id", "filme", "filme_detalhe", "data_favoritado"]
        read_only_fields = ["data_favoritado"]

    def validate_filme(self, filme):
        usuario = self.context["request"].user
        if Favorito.objects.filter(usuario=usuario, filme=filme).exists():
            raise serializers.ValidationError("Esse filme já está nos seus favoritos.")
        return filme

    def create(self, dados_validados):
        dados_validados["usuario"] = self.context["request"].user
        return Favorito.objects.create(**dados_validados)
