from django.contrib.auth.models import User
from rest_framework import serializers


class CadastroSerializer(serializers.ModelSerializer):
    """Cria um novo usuário a partir de nome, e-mail e senha.

    Usa o modelo de autenticação nativo do Django (User), conforme
    sugerido no enunciado — ele já guarda a senha com hash seguro.
    """

    password = serializers.CharField(write_only=True, min_length=4)
    confirmar_senha = serializers.CharField(write_only=True)
    nome = serializers.CharField(source="username")

    class Meta:
        model = User
        fields = ["nome", "email", "password", "confirmar_senha"]

    def validate(self, dados):
        if dados["password"] != dados.pop("confirmar_senha"):
            raise serializers.ValidationError(
                {"confirmar_senha": "As senhas não coincidem."}
            )
        return dados

    def validate_nome(self, valor):
        if User.objects.filter(username=valor).exists():
            raise serializers.ValidationError("Já existe um usuário com esse nome.")
        return valor

    def validate_email(self, valor):
        if valor and User.objects.filter(email=valor).exists():
            raise serializers.ValidationError("Já existe um usuário com esse e-mail.")
        return valor

    def create(self, dados_validados):
        return User.objects.create_user(
            username=dados_validados["username"],
            email=dados_validados.get("email", ""),
            password=dados_validados["password"],
        )
