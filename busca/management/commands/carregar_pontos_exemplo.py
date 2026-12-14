from django.conf import settings
from django.core.management.base import BaseCommand

from busca.models import PontoColeta
from residuos.models import Material

SUFIXO = " (exemplo)"

# Pontos FICTÍCIOS só para testar o mapa. Ficam perto de settings.MAPA_CENTRO.
EXEMPLOS = [
    {
        "nome": "Ecoponto Centro",
        "endereco": "Rua de Exemplo, 100",
        "bairro": "Centro",
        "deslocamento": (0.004, -0.003),
        "horario": "Seg. a sex., 8h às 17h",
        "telefone": "(00) 0000-0001",
        "categorias": ["PET", "Alumínio", "Vidro"],
    },
    {
        "nome": "Coleta Eletrônicos",
        "endereco": "Av. Modelo, 250",
        "bairro": "Jardim Exemplo",
        "deslocamento": (-0.012, 0.010),
        "horario": "Seg. a sáb., 9h às 18h",
        "telefone": "(00) 0000-0002",
        "categorias": ["Lixo Eletrônico", "Pilhas e Baterias", "Lâmpadas"],
    },
    {
        "nome": "Farmácia Parceira",
        "endereco": "Rua Teste, 45",
        "bairro": "Vila Modelo",
        "deslocamento": (0.020, 0.015),
        "horario": "Todos os dias, 7h às 22h",
        "telefone": "(00) 0000-0003",
        "categorias": ["Remédios vencidos"],
    },
    {
        "nome": "Cooperativa de Óleo",
        "endereco": "Travessa Fictícia, 12",
        "bairro": "Bairro Exemplo",
        "deslocamento": (-0.025, -0.018),
        "horario": "Seg. a sex., 7h às 16h",
        "telefone": "(00) 0000-0004",
        "categorias": ["Óleo de cozinha", "PET"],
    },
]


class Command(BaseCommand):
    help = "Cadastra (ou remove, com --remover) pontos de coleta FICTÍCIOS para testar o mapa."

    def add_arguments(self, parser):
        parser.add_argument("--remover", action="store_true", help="Apaga os pontos de exemplo.")

    def handle(self, *args, **opcoes):
        if opcoes["remover"]:
            pontos = PontoColeta.objects.filter(nome__endswith=SUFIXO)
            quantidade = pontos.count()
            pontos.delete()
            self.stdout.write(self.style.SUCCESS(f"{quantidade} ponto(s) de exemplo removido(s)."))
            return

        lat0, lng0 = settings.MAPA_CENTRO
        for dados in EXEMPLOS:
            ponto, criado = PontoColeta.objects.get_or_create(
                nome=dados["nome"] + SUFIXO,
                defaults={
                    "endereco": dados["endereco"],
                    "bairro": dados["bairro"],
                    "latitude": lat0 + dados["deslocamento"][0],
                    "longitude": lng0 + dados["deslocamento"][1],
                    "horario": dados["horario"],
                    "telefone": dados["telefone"],
                },
            )
            if criado:
                ponto.materiais.set(Material.objects.filter(categoria__nome__in=dados["categorias"]))
            self.stdout.write(f"{'criado' if criado else 'já existia'}: {ponto.nome}")
        self.stdout.write(self.style.WARNING(
            "Estes pontos são fictícios. Cadastre os reais em /admin/ e remova os de exemplo com --remover."
        ))
