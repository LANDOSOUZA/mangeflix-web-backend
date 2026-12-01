from unittest import mock

from django.contrib.auth.models import User
from django.test import override_settings
from rest_framework.test import APITestCase

from .catalogo import gravar_filmes, sincronizar_filmes

from .models import Favorito, Filme


@override_settings(FILMES_SINCRONIZAR=False)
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


JSON_PROFESSOR = [
    {"nome": "A Viagem de Chihiro", "imagem": "https://exemplo.com/a.jpg",
     "duração": "2 horas", "ano de lançamento": "2004", "nota": "5"},
    {"nome": "Ponyo", "imagem": "https://exemplo.com/b.jpg",
     "duração": "2.3 horas", "ano de lançamento": "2006", "nota": "3"},
]


class CatalogoDoProfessorTests(APITestCase):
    def test_grava_filmes_do_json_e_remove_os_antigos(self):
        Filme.objects.create(titulo="Antigo", ano_lancamento=2000, imagem="https://exemplo.com/x.jpg")
        criados, atualizados, _ = gravar_filmes(JSON_PROFESSOR)
        self.assertEqual((criados, atualizados), (2, 0))
        self.assertEqual(
            list(Filme.objects.order_by("titulo").values_list("titulo", flat=True)),
            ["A Viagem de Chihiro", "Ponyo"],
        )
        ponyo = Filme.objects.get(titulo="Ponyo")
        self.assertEqual(ponyo.duracao, "2.3 horas")
        self.assertEqual(ponyo.ano_lancamento, 2006)
        self.assertEqual(str(ponyo.nota), "3.0")

    def test_rodar_de_novo_nao_duplica(self):
        gravar_filmes(JSON_PROFESSOR)
        criados, atualizados, _ = gravar_filmes(JSON_PROFESSOR)
        self.assertEqual((criados, atualizados), (0, 2))
        self.assertEqual(Filme.objects.count(), 2)

    def test_lista_de_filmes_vem_do_json_do_professor(self):
        user = User.objects.create_user(username="u", password="senha123")
        self.client.force_authenticate(user=user)
        with mock.patch("filmes.catalogo.baixar_filmes", return_value=JSON_PROFESSOR):
            sincronizar_filmes(forcar=True)
            resposta = self.client.get("/api/filmes/")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual([f["titulo"] for f in resposta.data], ["A Viagem de Chihiro", "Ponyo"])
        self.assertEqual(resposta.data[0]["duracao"], "2 horas")

    def test_endereco_fora_do_ar_mantem_o_banco(self):
        Filme.objects.create(titulo="Guardado", ano_lancamento=2000, imagem="https://exemplo.com/x.jpg")
        with mock.patch("filmes.catalogo.baixar_filmes", side_effect=OSError("fora do ar")):
            sincronizar_filmes(forcar=True)
        self.assertTrue(Filme.objects.filter(titulo="Guardado").exists())
