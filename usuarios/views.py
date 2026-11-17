from rest_framework import generics, permissions

from .serializers import CadastroSerializer


class CadastroView(generics.CreateAPIView):
    """POST /api/cadastro/ — qualquer visitante pode criar uma conta."""

    serializer_class = CadastroSerializer
    permission_classes = [permissions.AllowAny]
