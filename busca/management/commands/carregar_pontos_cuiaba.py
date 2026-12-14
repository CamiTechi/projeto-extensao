"""Cadastra pontos de coleta REAIS de Cuiabá-MT (comando: carregar_pontos_cuiaba).

Os nomes, endereços, horários e materiais abaixo vêm de fontes públicas (Green Eletron, eCycle,
Pantanal Shopping, Sistema Fiemt). As coordenadas NÃO estão fixas no código: o comando as
descobre pelo Nominatim/OpenStreetMap a partir do endereço (precisa de internet) e mostra o que
encontrou, para você conferir no mapa. Pontos cujo local não for encontrado são pulados em vez de
cair num lugar errado.

Uso:
    python manage.py carregar_pontos_cuiaba             # busca coordenadas e salva
    python manage.py carregar_pontos_cuiaba --simular   # só mostra as coordenadas, não salva
    python manage.py carregar_pontos_cuiaba --remover   # apaga os pontos desta lista

Horários e programas mudam: confirme por telefone antes de ir e ajuste em /admin/.
"""
from django.core.management.base import BaseCommand

from busca.geocodificacao import ServicoIndisponivel, _nominatim
from busca.models import PontoColeta
from residuos.models import Material

# Caixa que envolve Cuiabá e Várzea Grande; resultado fora dela é descartado (homônimos de rua).
LAT_MIN, LAT_MAX = -15.75, -15.45
LNG_MIN, LNG_MAX = -56.25, -55.95

CIDADE = {"city": "Cuiabá", "state": "Mato Grosso"}

# Conjuntos de materiais (categoria -> nomes; None = a categoria inteira).
PILHAS = {"Pilhas e Baterias": None}
ELETRONICOS_PEQUENOS = {
    "Lixo Eletrônico": [
        "Celulares e tablets", "Computadores e notebooks", "Cabos, carregadores e fontes",
        "Pequenos eletroeletrônicos",
    ],
}
SO_LED = {"Lâmpadas": ["LED"]}
REMEDIOS = {"Remédios vencidos": None}
FIEMT = {
    "Óleo de cozinha": None,
    "PET": ["Garrafas PET", "Tampas plásticas", "Frascos PET", "Potes PET"],
    "Alumínio": ["Latas de bebidas", "Tampas de alumínio"],
    "Lixo Eletrônico": ["Pequenos eletroeletrônicos"],
}


def somar(*conjuntos):
    resultado = {}
    for conjunto in conjuntos:
        resultado.update(conjunto)
    return resultado


# "consultas": tentativas no Nominatim, na ordem. Estabelecimentos conhecidos (shoppings) são
# mais confiáveis pelo nome; avenidas longas, pelo número, só quando o nome falha.
PONTOS = [
    {
        "nome": "Pantanal Shopping — Descarte Consciente",
        "endereco": "Av. Historiador Rubens de Mendonça, 3300",
        "bairro": "Jardim Aclimação",
        "horario": "Shopping: seg a sáb 10h–22h; dom e feriados 14h–22h. Confirme o horário do ponto de descarte.",
        "telefone": "",
        "materiais": somar(PILHAS, ELETRONICOS_PEQUENOS, SO_LED, {"Óleo de cozinha": None}),
        "consultas": [
            {"q": "Pantanal Shopping, Cuiabá, Mato Grosso"},
            {"street": "3300 Avenida Historiador Rubens de Mendonça", **CIDADE},
        ],
    },
    {
        "nome": "Shopping Popular — Ponto de entrega voluntária",
        "endereco": "Av. Carmindo de Campos, s/n",
        "bairro": "Dom Aquino",
        "cep": "78015-020",
        "horario": "",
        "telefone": "",
        "materiais": somar(PILHAS, ELETRONICOS_PEQUENOS, SO_LED),
        "consultas": [
            {"q": "Shopping Popular, Avenida Carmindo de Campos, Cuiabá, Mato Grosso"},
            {"street": "Avenida Carmindo de Campos", **CIDADE},
        ],
    },
    {
        "nome": "Shopping Estação Cuiabá — Ponto de entrega voluntária",
        "endereco": "Av. Miguel Sutil, 9300",
        "bairro": "Santa Rosa",
        "cep": "78040-365",
        "horario": "",
        "telefone": "",
        "materiais": somar(PILHAS, ELETRONICOS_PEQUENOS, SO_LED),
        "consultas": [
            {"q": "Shopping Estação Cuiabá, Cuiabá, Mato Grosso"},
            {"street": "9300 Avenida Miguel Sutil", **CIDADE},
        ],
    },
    {
        "nome": "Ecoponto Sistema Fiemt (Lixo Zero)",
        "endereco": "Av. Historiador Rubens de Mendonça, 4193",
        "bairro": "Bosque da Saúde",
        "horario": "Seg a sex, 8h–18h (confirmar: divulgado em 2022 como ação temporária)",
        "telefone": "(65) 3611-1500",
        "materiais": FIEMT,
        "consultas": [
            {"q": "Federação das Indústrias do Estado de Mato Grosso, Cuiabá"},
            {"q": "Sistema Fiemt, Avenida Historiador Rubens de Mendonça, Cuiabá"},
            {"street": "4193 Avenida Historiador Rubens de Mendonça", **CIDADE},
        ],
    },
    {
        "nome": "Assaí Atacadista Coxipó — Coleta de pilhas",
        "endereco": "Rua Fernando Corrêa da Costa, 4875",
        "bairro": "Coxipó",
        "horario": "",
        "telefone": "",
        "materiais": PILHAS,
        "consultas": [
            {"q": "Assaí Atacadista, Rua Fernando Corrêa da Costa, Coxipó, Cuiabá"},
            {"street": "4875 Rua Fernando Corrêa da Costa", **CIDADE},
        ],
    },
    {
        "nome": "Multicasa (Loja 4) — Coleta de pilhas",
        "endereco": "Av. Carmindo de Campos, 889",
        "bairro": "Coxipó da Ponte",
        "horario": "",
        "telefone": "",
        "materiais": PILHAS,
        "consultas": [{"street": "889 Avenida Carmindo de Campos", **CIDADE}],
    },
    {
        "nome": "Mix Útil Comércio Hidroelétrico — Coleta de pilhas",
        "endereco": "Av. Brasília, 146",
        "bairro": "Jardim das Américas",
        "horario": "",
        "telefone": "",
        "materiais": PILHAS,
        "consultas": [{"street": "146 Avenida Brasília", **CIDADE}],
    },
    {
        "nome": "Eletrônica Franlin — Coleta de pilhas",
        "endereco": "Rua Pernambuco, 03, Qd. 68",
        "bairro": "CPA II",
        "horario": "",
        "telefone": "",
        "materiais": PILHAS,
        "consultas": [{"street": "3 Rua Pernambuco", **CIDADE}],
    },
    {
        "nome": "Drogasil Bosque da Saúde — Pilhas e medicamentos",
        "endereco": "Av. Historiador Rubens de Mendonça, 1509",
        "bairro": "Bosque da Saúde",
        "horario": "",
        "telefone": "(65) 3641-8659",
        "materiais": somar(PILHAS, REMEDIOS),
        "consultas": [{"street": "1509 Avenida Historiador Rubens de Mendonça", **CIDADE}],
    },
    {
        "nome": "Phloraceae Farmácia de Manipulação — Medicamentos vencidos",
        "endereco": "Av. Isaac Póvoas, 1326",
        "bairro": "Goiabeiras",
        "horario": "Seg a sex 7h30–18h30; sáb 7h30–13h",
        "telefone": "(65) 3315-1000",
        "materiais": REMEDIOS,
        "consultas": [{"street": "1326 Avenida Isaac Póvoas", **CIDADE}],
    },
    {
        "nome": "Drogasil Dom Aquino — Medicamentos vencidos",
        "endereco": "Av. General Melo, 18",
        "bairro": "Dom Aquino",
        "horario": "",
        "telefone": "(65) 99931-5314",
        "materiais": REMEDIOS,
        "consultas": [{"street": "18 Avenida General Melo", **CIDADE}],
    },
    {
        "nome": "Drogasil Araés — Medicamentos vencidos",
        "endereco": "Av. Marechal Deodoro, 98",
        "bairro": "Araés",
        "horario": "",
        "telefone": "(65) 3621-4399",
        "materiais": REMEDIOS,
        "consultas": [{"street": "98 Avenida Marechal Deodoro", **CIDADE}],
    },
    {
        "nome": "Drogasil Quilombo — Medicamentos vencidos",
        "endereco": "Av. Presidente Getúlio Vargas, 1328",
        "bairro": "Quilombo",
        "horario": "",
        "telefone": "(65) 99939-0434",
        "materiais": REMEDIOS,
        "consultas": [{"street": "1328 Avenida Presidente Getúlio Vargas", **CIDADE}],
    },
    {
        "nome": "Drogasil Baú — Medicamentos vencidos",
        "endereco": "Av. Historiador Rubens de Mendonça, 400",
        "bairro": "Baú",
        "horario": "",
        "telefone": "(65) 3027-2896",
        "materiais": REMEDIOS,
        "consultas": [{"street": "400 Avenida Historiador Rubens de Mendonça", **CIDADE}],
    },
    # ---- Acrescentados em dez/2026 ----
]

VIDRO = {"Vidro": ["Garrafas de vidro", "Potes e frascos de vidro"]}
PLASTICO_METAL = {
    "PET": ["Garrafas PET", "Frascos PET", "Potes PET"],
    "Alumínio": ["Latas de bebidas"],
}
LIXO_ZERO = somar(
    VIDRO, PLASTICO_METAL, {"Óleo de cozinha": None, "Lixo Eletrônico": ["Pequenos eletroeletrônicos"]}
)


def ponto(nome, endereco, bairro, materiais, consultas, horario="", telefone=""):
    return {"nome": nome, "endereco": endereco, "bairro": bairro, "materiais": materiais,
            "consultas": consultas, "horario": horario, "telefone": telefone}


def rua(logradouro, cidade="Cuiabá"):
    return [{"street": logradouro, "city": cidade, "state": "Mato Grosso"}]


PONTOS += [
    ponto("Ecoponto Lixo Zero — Comper Jardim Itália", "Estacionamento do Comper Jardim Itália",
          "Jardim Itália", LIXO_ZERO, [{"q": "Comper Jardim Itália, Cuiabá"}],
          horario="7h–22h (informação de 2022; confirmar)"),
    ponto("Ecoponto Lixo Zero — Comper Avenida do CPA", "Av. Historiador Rubens de Mendonça, ao lado da Havan",
          "", LIXO_ZERO, [{"q": "Comper, Avenida Historiador Rubens de Mendonça, Cuiabá"}],
          horario="7h–22h (informação de 2022; confirmar)"),
    ponto("Ecoponto ReciclaMT — Câmara Municipal", "Praça Barão de Melgaço, s/n", "Centro",
          somar(VIDRO, PLASTICO_METAL, {"Lixo Eletrônico": ["Pequenos eletroeletrônicos"]}),
          [{"q": "Câmara Municipal de Cuiabá"}], telefone="(65) 3617-1500"),
    ponto("Drogasil Jardim das Américas — Medicamentos vencidos", "Av. Brasília, 443",
          "Jardim das Américas", REMEDIOS, rua("443 Avenida Brasília"), telefone="(65) 99933-3331"),
    ponto("Drogasil Bandeirantes — Medicamentos vencidos", "Rua Diogo Domingos Ferreira, 584",
          "Bandeirantes", REMEDIOS, rua("584 Rua Diogo Domingos Ferreira"), telefone="(65) 99935-6062"),
    ponto("Drogasil Boa Esperança — Medicamentos vencidos", "Av. Fernando Corrêa da Costa, 2431",
          "Boa Esperança", REMEDIOS, rua("2431 Avenida Fernando Corrêa da Costa")),
    ponto("Raia Drogasil Várzea Grande — Medicamentos vencidos", "Av. Alzira Santana, 1568, Várzea Grande",
          "Centro-Sul", REMEDIOS, rua("1568 Avenida Alzira Santana", "Várzea Grande")),
]


def dentro_de_cuiaba(lat, lng):
    return LAT_MIN <= lat <= LAT_MAX and LNG_MIN <= lng <= LNG_MAX


def descobrir_coordenadas(consultas, buscar=None):
    """Tenta cada consulta na ordem e devolve (lat, lng, consulta usada) ou None.

    Levanta ServicoIndisponivel se o Nominatim não responder (sem internet, bloqueio etc.).
    """
    buscar = buscar or _nominatim  # resolvido na hora da chamada (assim os testes podem trocá-lo)
    for consulta in consultas:
        achado = buscar(**consulta)
        if achado and dentro_de_cuiaba(*achado):
            return achado[0], achado[1], consulta
    return None


def materiais_do_ponto(especificacao):
    materiais = []
    for categoria, nomes in especificacao.items():
        filtro = Material.objects.filter(categoria__nome=categoria)
        if nomes is not None:
            filtro = filtro.filter(nome__in=nomes)
        materiais.extend(filtro)
    return materiais


class Command(BaseCommand):
    help = "Cadastra pontos de coleta reais de Cuiabá-MT (coordenadas buscadas no OpenStreetMap)."

    def add_arguments(self, parser):
        parser.add_argument("--simular", action="store_true", help="Mostra as coordenadas sem salvar nada.")
        parser.add_argument("--remover", action="store_true", help="Apaga os pontos desta lista.")

    def handle(self, *args, **opcoes):
        if opcoes["remover"]:
            pontos = PontoColeta.objects.filter(nome__in=[p["nome"] for p in PONTOS])
            quantidade = pontos.count()
            pontos.delete()
            self.stdout.write(self.style.SUCCESS(f"{quantidade} ponto(s) removido(s)."))
            return

        salvos = pulados = 0
        for dados in PONTOS:
            try:
                achado = descobrir_coordenadas(dados["consultas"])
            except ServicoIndisponivel as erro:
                self.stderr.write(self.style.ERROR(
                    f"Não consegui falar com o Nominatim ({erro}). Confira a internet e rode de novo; "
                    "nada foi salvo para os pontos restantes."
                ))
                break
            if achado is None:
                pulados += 1
                self.stdout.write(self.style.WARNING(
                    f"PULADO (local não encontrado no mapa): {dados['nome']} — {dados['endereco']}. "
                    "Cadastre-o em /admin/ com as coordenadas do OpenStreetMap."
                ))
                continue

            lat, lng, consulta = achado
            origem = "pelo nome do local" if "q" in consulta else "pelo endereço (pode ser aproximado na avenida)"
            self.stdout.write(f"{dados['nome']}: {lat:.5f}, {lng:.5f} — achado {origem}")
            if opcoes["simular"]:
                continue

            ponto, criado = PontoColeta.objects.update_or_create(
                nome=dados["nome"],
                defaults={
                    "endereco": dados["endereco"],
                    "bairro": dados["bairro"],
                    "cep": dados.get("cep", ""),
                    "latitude": lat,
                    "longitude": lng,
                    "horario": dados["horario"],
                    "telefone": dados["telefone"],
                    "ativo": True,
                },
            )
            ponto.materiais.set(materiais_do_ponto(dados["materiais"]))
            salvos += 1

        if opcoes["simular"]:
            self.stdout.write("Modo simulação: nada foi salvo.")
        else:
            self.stdout.write(self.style.SUCCESS(f"{salvos} ponto(s) salvo(s), {pulados} pulado(s)."))
        self.stdout.write(self.style.WARNING(
            "Confira cada marcador em /busca/mapa/ e ligue para confirmar horários antes de divulgar. "
            "Os pontos fictícios antigos saem com: python manage.py carregar_pontos_exemplo --remover"
        ))
