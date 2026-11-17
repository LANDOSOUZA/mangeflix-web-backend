from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from .models import Favorito, Filme


class FilmesEFavoritosTests(APITestCase):
    def setUp(self):
        self.filme1 = Filme.objects.create(
            titulo="Filme 1",
            sinopse="Sinopse 1",
            genero="Drama",
            ano_lancamento=2020,
            imagem="https://placehold.co/400x600",
        )
        self.filme2 = Filme.objects.create(
            titulo="Filme 2",
            sinopse="Sinopse 2",
            genero="Ação",
            ano_lancamento=2021,
            imagem="https://placehold.co/400x600",
        )
        self.usuario1 = User.objects.create_user(username="user1", password="senha123")
        self.usuario2 = User.objects.create_user(username="user2", password="senha123")

    def _autenticar(self, usuario):
        self.client.force_authenticate(user=usuario)

    def test_lista_filmes_exige_autenticacao(self):
        resposta = self.client.get("/api/filmes/")
        self.assertEqual(resposta.status_code, 401)

    def test_lista_filmes_autenticado(self):
        self._autenticar(self.usuario1)
        resposta = self.client.get("/api/filmes/")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(len(resposta.data), 2)

    def test_adicionar_favorito(self):
        self._autenticar(self.usuario1)
        resposta = self.client.post("/api/favoritos/", {"filme": self.filme1.id})
        self.assertEqual(resposta.status_code, 201)
        self.assertTrue(
            Favorito.objects.filter(usuario=self.usuario1, filme=self.filme1).exists()
        )

    def test_nao_pode_favoritar_o_mesmo_filme_duas_vezes(self):
        self._autenticar(self.usuario1)
        self.client.post("/api/favoritos/", {"filme": self.filme1.id})
        resposta = self.client.post("/api/favoritos/", {"filme": self.filme1.id})
        self.assertEqual(resposta.status_code, 400)

    def test_usuario_so_ve_os_proprios_favoritos(self):
        Favorito.objects.create(usuario=self.usuario1, filme=self.filme1)
        Favorito.objects.create(usuario=self.usuario2, filme=self.filme2)

        self._autenticar(self.usuario1)
        resposta = self.client.get("/api/favoritos/")
        self.assertEqual(len(resposta.data), 1)
        self.assertEqual(resposta.data[0]["filme"], self.filme1.id)

    def test_usuario_nao_remove_favorito_de_outro(self):
        favorito_do_user2 = Favorito.objects.create(usuario=self.usuario2, filme=self.filme2)

        self._autenticar(self.usuario1)
        resposta = self.client.delete(f"/api/favoritos/{favorito_do_user2.id}/")
        self.assertEqual(resposta.status_code, 404)
        self.assertTrue(Favorito.objects.filter(id=favorito_do_user2.id).exists())

    def test_remover_proprio_favorito(self):
        favorito = Favorito.objects.create(usuario=self.usuario1, filme=self.filme1)

        self._autenticar(self.usuario1)
        resposta = self.client.delete(f"/api/favoritos/{favorito.id}/")
        self.assertEqual(resposta.status_code, 204)
        self.assertFalse(Favorito.objects.filter(id=favorito.id).exists())
