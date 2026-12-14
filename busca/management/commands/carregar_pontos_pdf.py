"""Cadastra os pontos da planilha em PDF (já com coordenadas, não precisa de internet)."""
import json
from pathlib import Path

from django.core.management.base import BaseCommand

from busca.models import PontoColeta

from .carregar_pontos_cuiaba import materiais_do_ponto


class Command(BaseCommand):
    help = "Cadastra os pontos de pontos_pdf.json que ainda não existem."

    def handle(self, *args, **opcoes):
        arquivo = Path(__file__).with_name("pontos_pdf.json")
        novos = 0
        for dados in json.loads(arquivo.read_text(encoding="utf-8")):
            materiais = dados.pop("materiais")
            ponto, criado = PontoColeta.objects.get_or_create(nome=dados.pop("nome"), defaults=dados)
            if criado:
                ponto.materiais.set(materiais_do_ponto(materiais))
                novos += 1
        self.stdout.write(self.style.SUCCESS(f"{novos} ponto(s) novo(s) cadastrado(s)."))
