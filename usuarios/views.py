from rest_framework import generics, permissions

from .serializers import CadastroSerializer


class CadastroView(generics.CreateAPIView):
    """POST /api/cadastro/ — qualquer visitante pode criar uma conta."""

    serializer_class = CadastroSerializer
    permission_classes = [permissions.AllowAny]


from rest_framework_simplejwt.views import TokenObtainPairView

from .serializers import LoginSerializer


class LoginView(TokenObtainPairView):
    """POST /api/login/ — aceita usuário ou e-mail e devolve os tokens JWT."""

    serializer_class = LoginSerializer
