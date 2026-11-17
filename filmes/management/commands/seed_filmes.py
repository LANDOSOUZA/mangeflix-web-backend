from django.core.management.base import BaseCommand

from filmes.models import Filme

# Dados fictícios (não são filmes reais, pra não ter imagem/sinopse com
# direitos autorais) — o enunciado só exige pelo menos 10 filmes no banco,
# com título, sinopse, gênero, ano e imagem.
FILMES_SEED = [
    {
        "titulo": "Além das Estrelas",
        "sinopse": "Uma tripulação parte rumo ao desconhecido em busca de um novo lar para a humanidade.",
        "genero": "Ficção Científica",
        "ano_lancamento": 2021,
        "imagem": "https://placehold.co/400x600?text=Alem+das+Estrelas",
    },
    {
        "titulo": "Velocidade Máxima",
        "sinopse": "Um piloto aposentado volta às pistas para uma última corrida decisiva.",
        "genero": "Ação",
        "ano_lancamento": 2019,
        "imagem": "https://placehold.co/400x600?text=Velocidade+Maxima",
    },
    {
        "titulo": "Entre Mundos",
        "sinopse": "Duas pessoas de realidades diferentes se encontram por um acidente no tempo.",
        "genero": "Drama",
        "ano_lancamento": 2022,
        "imagem": "https://placehold.co/400x600?text=Entre+Mundos",
    },
    {
        "titulo": "A Última Expedição",
        "sinopse": "Um grupo de exploradores enfrenta uma floresta inexplorada em busca de um tesouro perdido.",
        "genero": "Aventura",
        "ano_lancamento": 2020,
        "imagem": "https://placehold.co/400x600?text=A+Ultima+Expedicao",
    },
    {
        "titulo": "Risos da Madrugada",
        "sinopse": "Uma noite de confusões transforma a vida de três amigos para sempre.",
        "genero": "Comédia",
        "ano_lancamento": 2018,
        "imagem": "https://placehold.co/400x600?text=Risos+da+Madrugada",
    },
    {
        "titulo": "Sombra Silenciosa",
        "sinopse": "Um detetive investiga uma série de crimes que ninguém mais consegue explicar.",
        "genero": "Suspense",
        "ano_lancamento": 2023,
        "imagem": "https://placehold.co/400x600?text=Sombra+Silenciosa",
    },
    {
        "titulo": "Coração de Gelo",
        "sinopse": "Em uma cidade congelada, uma jovem luta para reacender a esperança de seu povo.",
        "genero": "Fantasia",
        "ano_lancamento": 2017,
        "imagem": "https://placehold.co/400x600?text=Coracao+de+Gelo",
    },
    {
        "titulo": "Vidas Cruzadas",
        "sinopse": "Histórias de desconhecidos se entrelaçam numa só noite em uma grande metrópole.",
        "genero": "Drama",
        "ano_lancamento": 2024,
        "imagem": "https://placehold.co/400x600?text=Vidas+Cruzadas",
    },
    {
        "titulo": "Guardiões do Abismo",
        "sinopse": "Uma equipe de cientistas descobre uma civilização perdida no fundo do oceano.",
        "genero": "Aventura",
        "ano_lancamento": 2016,
        "imagem": "https://placehold.co/400x600?text=Guardioes+do+Abismo",
    },
    {
        "titulo": "O Último Suspiro",
        "sinopse": "Um soldado tenta voltar para casa em meio ao caos de uma guerra que não escolheu.",
        "genero": "Guerra",
        "ano_lancamento": 2015,
        "imagem": "https://placehold.co/400x600?text=O+Ultimo+Suspiro",
    },
    {
        "titulo": "Labirinto de Espelhos",
        "sinopse": "Uma mulher precisa escapar de uma mansão onde nada é o que parece.",
        "genero": "Terror",
        "ano_lancamento": 2025,
        "imagem": "https://placehold.co/400x600?text=Labirinto+de+Espelhos",
    },
    {
        "titulo": "Caminhos Opostos",
        "sinopse": "Dois irmãos escolhem caminhos diferentes e se reencontram anos depois.",
        "genero": "Drama",
        "ano_lancamento": 2014,
        "imagem": "https://placehold.co/400x600?text=Caminhos+Opostos",
    },
]


class Command(BaseCommand):
    help = "Popula o banco com um catálogo de filmes fictícios (seed idempotente)."

    def handle(self, *args, **options):
        criados = 0
        atualizados = 0
        for dados in FILMES_SEED:
            _, foi_criado = Filme.objects.update_or_create(
                titulo=dados["titulo"], defaults=dados
            )
            if foi_criado:
                criados += 1
            else:
                atualizados += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Seed concluído: {criados} filmes criados, {atualizados} atualizados "
                f"(total no banco: {Filme.objects.count()})."
            )
        )
