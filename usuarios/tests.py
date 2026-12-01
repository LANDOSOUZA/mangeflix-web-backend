from django.contrib.auth.models import User
from rest_framework.test import APITestCase


class CadastroTests(APITestCase):
    def test_cadastro_cria_usuario(self):
        resposta = self.client.post(
            "/api/cadastro/",
            {
                "nome": "fulano",
                "email": "fulano@teste.com",
                "password": "senha123",
                "confirmar_senha": "senha123",
            },
            format="json",
        )
        self.assertEqual(resposta.status_code, 201)
        self.assertTrue(User.objects.filter(username="fulano").exists())

    def test_cadastro_recusa_nome_duplicado(self):
        User.objects.create_user(username="fulano", password="senha123")
        resposta = self.client.post(
            "/api/cadastro/",
            {
                "nome": "fulano",
                "email": "outro@teste.com",
                "password": "senha123",
                "confirmar_senha": "senha123",
            },
            format="json",
        )
        self.assertEqual(resposta.status_code, 400)

    def test_cadastro_recusa_senhas_diferentes(self):
        resposta = self.client.post(
            "/api/cadastro/",
            {
                "nome": "fulano2",
                "email": "f2@teste.com",
                "password": "senha123",
                "confirmar_senha": "outra_senha",
            },
            format="json",
        )
        self.assertEqual(resposta.status_code, 400)

    def test_login_com_credenciais_corretas(self):
        User.objects.create_user(username="fulano", password="senha123")
        resposta = self.client.post(
            "/api/login/",
            {"username": "fulano", "password": "senha123"},
            format="json",
        )
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("access", resposta.data)

    def test_login_com_senha_errada(self):
        User.objects.create_user(username="fulano", password="senha123")
        resposta = self.client.post(
            "/api/login/",
            {"username": "fulano", "password": "errada"},
            format="json",
        )
        self.assertEqual(resposta.status_code, 401)

    def test_login_com_email(self):
        User.objects.create_user(username="fulano", email="fulano@teste.com", password="senha123")
        resposta = self.client.post(
            "/api/login/",
            {"username": "fulano@teste.com", "password": "senha123"},
            format="json",
        )
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("access", resposta.data)
