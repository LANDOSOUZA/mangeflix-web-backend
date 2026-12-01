"""Catálogo de filmes vindo do JSON de referência do professor.

O app consome os filmes de FILMES_URL (settings). A API baixa esse JSON,
grava/atualiza os filmes no banco (usando o título como chave) e remove os
que não estão mais na lista. Se o endereço estiver fora do ar, a API
continua servindo o que já está no banco.
"""

import json
import logging
import time
import urllib.request
from decimal import Decimal, InvalidOperation

from django.conf import settings
from django.db import transaction

from .models import Filme

logger = logging.getLogger(__name__)

# Evita baixar o JSON a cada requisição: no máximo uma vez a cada 5 minutos.
INTERVALO_SEGUNDOS = 300
_ultima_sincronizacao = 0.0


def _campo(item, *nomes, padrao=""):
    """Pega o primeiro campo que existir (o JSON usa chaves com acento)."""
    for nome in nomes:
        if nome in item and item[nome] not in (None, ""):
            return item[nome]
    return padrao


def _converter(item):
    try:
        nota = Decimal(str(_campo(item, "nota", padrao="")).replace(",", "."))
    except InvalidOperation:
        nota = None
    try:
        ano = int(_campo(item, "ano de lançamento", "ano_lancamento", "ano", padrao=0))
    except (TypeError, ValueError):
        ano = 0
    return {
        "titulo": str(_campo(item, "nome", "titulo")).strip(),
        "imagem": _campo(item, "imagem"),
        "duracao": str(_campo(item, "duração", "duracao")),
        "ano_lancamento": ano,
        "nota": nota,
    }


def baixar_filmes(url=None):
    url = url or settings.FILMES_URL
    with urllib.request.urlopen(url, timeout=10) as resposta:
        return json.loads(resposta.read().decode("utf-8"))


@transaction.atomic
def gravar_filmes(dados):
    """Grava a lista do JSON no banco. Retorna (criados, atualizados, removidos)."""
    criados = atualizados = 0
    titulos = []
    for item in dados:
        campos = _converter(item)
        if not campos["titulo"]:
            continue
        titulos.append(campos["titulo"])
        _, foi_criado = Filme.objects.update_or_create(
            titulo=campos.pop("titulo"), defaults=campos
        )
        if foi_criado:
            criados += 1
        else:
            atualizados += 1
    removidos, _ = Filme.objects.exclude(titulo__in=titulos).delete()
    return criados, atualizados, removidos


def sincronizar_filmes(forcar=False):
    """Atualiza o banco com o JSON do professor, se já passou o intervalo."""
    global _ultima_sincronizacao
    if not getattr(settings, "FILMES_SINCRONIZAR", True):
        return
    agora = time.monotonic()
    if not forcar and _ultima_sincronizacao and agora - _ultima_sincronizacao < INTERVALO_SEGUNDOS:
        return
    try:
        dados = baixar_filmes()
        if isinstance(dados, list) and dados:
            gravar_filmes(dados)
            _ultima_sincronizacao = agora
    except Exception:  # endereço fora do ar: segue com o que está no banco
        logger.exception("Não foi possível baixar os filmes de %s", settings.FILMES_URL)
