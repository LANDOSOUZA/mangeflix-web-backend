from django.conf import settings
from django.core.management.base import BaseCommand

from filmes.catalogo import baixar_filmes, gravar_filmes


class Command(BaseCommand):
    help = "Importa agora os filmes do JSON do professor (settings.FILMES_URL)."

    def handle(self, *args, **options):
        self.stdout.write(f"Baixando {settings.FILMES_URL} ...")
        criados, atualizados, removidos = gravar_filmes(baixar_filmes())
        self.stdout.write(
            self.style.SUCCESS(
                f"Importação concluída: {criados} criados, {atualizados} atualizados, "
                f"{removidos} registros removidos (filmes fora da lista e seus favoritos)."
            )
        )
