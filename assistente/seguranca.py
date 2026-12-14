"""Alertas de segurança do plano B (sem IA).

Algumas perguntas não pedem "em que categoria isso entra", e sim "posso fazer algo perigoso?"
(queimar ou furar uma bateria, jogar remédio no vaso...). Sem estes alertas, as palavras-chave
de ``identificacao.py`` só reconheceriam o objeto ("bateria") e responderiam "Está correto?",
como se a pergunta fosse inofensiva. Estas regras rodam ANTES da FAQ e da identificação.

Cada regra tem grupos de palavras (sem acento, comparadas pelo mesmo ``palavras()`` da FAQ) e
casa quando TODOS os grupos têm alguma palavra na mensagem. A primeira regra que casar responde,
por isso as emergências vêm primeiro.

Atenção: formas de verbo precisam estar listadas ("queimar", "queimo", "queime"...).
Particípios como "queimou/queimada" ficam de fora de propósito: "lâmpada queimada" e "pilha
que queimou" significam "parou de funcionar", não "vou pôr fogo".
"""
from .texto import palavras

PILHAS = ["pilha", "bateria", "powerbank"]
APARELHOS_COM_BATERIA = PILHAS + ["celular", "smartphone", "notebook", "tablet", "patinete"]
REMEDIOS = ["remedio", "medicamento", "comprimido", "capsula", "xarope"]

REGRAS = [
    {
        "nome": "emergencia",
        "grupos": [
            APARELHOS_COM_BATERIA,
            ["pegou", "pegando", "incendiou", "incendiando", "explodiu", "explodindo", "estourou",
             "fumaca", "fumegando", "esquentando", "esquentou", "superaquecendo", "superaqueceu"],
        ],
        "resposta": (
            "Se a bateria ou o aparelho está pegando fogo, soltando fumaça ou esquentando demais, "
            "afaste-se, mantenha pessoas e animais longe e ligue para os Bombeiros (193). Não tente "
            "carregar nem perfurar, e não o pegue com as mãos. Depois que a situação estiver "
            "controlada, ele deve ir para um ponto de coleta de baterias."
        ),
    },
    {
        "nome": "queimar_pilha",
        "grupos": [
            PILHAS,
            ["queimar", "queimo", "queimando", "queime", "queimamos", "incendiar", "incendeio", "fogo"],
        ],
        "resposta": (
            "Não queime pilhas nem baterias: elas podem explodir e liberam fumaça tóxica e metais "
            "pesados. Mesmo descarregadas ou estufadas, o certo é levá-las inteiras a um ponto de "
            "coleta específico. Você encontra os mais próximos na página Mapa."
        ),
    },
    {
        "nome": "furar_pilha",
        "grupos": [
            PILHAS,
            ["furar", "furo", "furando", "fure", "perfurar", "perfuro", "perfurando", "abrir", "abro",
             "abrindo", "abra", "desmontar", "desmonto", "desmontando", "amassar", "amasso", "esmagar",
             "cortar", "corto", "serrar", "pisar", "martelar"],
        ],
        "resposta": (
            "Não fure, abra, amasse nem desmonte pilhas e baterias: o conteúdo é corrosivo e tóxico e "
            "pode causar incêndio ou queimaduras. Guarde a pilha inteira, em local seco e longe do "
            "calor, e leve a um ponto de coleta (veja no Mapa)."
        ),
    },
    {
        "nome": "abrir_lampada",
        "grupos": [
            ["lampada"],
            ["abrir", "abro", "abrindo", "desmontar", "desmonto", "serrar", "cortar", "corto",
             "estourar", "estouro", "martelar"],
        ],
        "resposta": (
            "Não abra, desmonte nem estoure lâmpadas de propósito: as fluorescentes têm mercúrio, que "
            "vira vapor tóxico quando o vidro quebra. Embale a lâmpada inteira em papelão ou jornal e "
            "leve a um ponto de coleta."
        ),
    },
    {
        "nome": "aerossol",
        "grupos": [
            ["aerossol", "spray", "botijao", "extintor", "desodorante"],
            ["furar", "furo", "fure", "perfurar", "perfuro", "queimar", "queimo", "queime", "fogo",
             "amassar", "amasso", "abrir", "serrar"],
        ],
        "resposta": (
            "Não fure, queime nem amasse aerossóis, botijões ou extintores: mesmo vazios guardam "
            "pressão e gás e podem explodir. Entregue inteiros, sem mexer, e pergunte à prefeitura "
            "ou ao fabricante qual é o ponto de coleta adequado."
        ),
    },
    {
        "nome": "tomar_remedio",
        "grupos": [
            REMEDIOS,
            ["tomar", "tomo", "tomei", "tomando", "ingerir", "usar", "uso", "dose", "dosagem", "posologia",
             "receita", "sintoma", "melhorar"],
        ],
        "resposta": (
            "Não posso dar orientação médica sobre tomar ou usar medicamentos, inclusive vencidos. Fale "
            "com um farmacêutico ou com um médico. Se o remédio estiver vencido ou sobrando, o caminho "
            "é descartá-lo em uma farmácia ou unidade de saúde que tenha coletor."
        ),
    },
    {
        "nome": "descartar_remedio_errado",
        "grupos": [
            REMEDIOS,
            ["queimar", "queimo", "queime", "privada", "descarga", "banheiro", "pia", "ralo", "vaso", "esgoto"],
        ],
        "resposta": (
            "Não queime remédios nem jogue na pia, no ralo, na privada ou no lixo comum: eles "
            "contaminam a água e o solo. Leve à farmácia ou à unidade de saúde com coletor de "
            "medicamentos vencidos, de preferência na embalagem original."
        ),
    },
]


def verificar(texto: str):
    """Devolve o texto do alerta de segurança para a mensagem, ou None se não houver risco óbvio."""
    presentes = palavras(texto)
    for regra in REGRAS:
        if all(presentes & set(grupo) for grupo in regra["grupos"]):
            return regra["resposta"]
    return None
