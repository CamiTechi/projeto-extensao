"""Base de perguntas frequentes (US17).

Cada item tem grupos de palavras: a pergunta "casa" quando pelo menos DOIS grupos têm alguma
palavra presente na mensagem (assim 'pilha' sozinha não dispara a resposta de 'pilha no lixo').
Serve de plano B quando a IA está fora do ar e de base de conhecimento para o prompt da IA.
"""
from .texto import palavras

FAQ = [
    {
        "pergunta": "Posso jogar pilhas e baterias no lixo comum?",
        "grupos": [["pilha", "bateria"], ["lixo", "comum", "jogar", "joguei"]],
        "resposta": (
            "Não. Pilhas e baterias têm metais pesados que contaminam o solo e a água. "
            "Leve-as a um ponto de coleta específico, mesmo que estejam descarregadas."
        ),
    },
    {
        "pergunta": "Posso jogar óleo de cozinha na pia?",
        "grupos": [["oleo"], ["pia", "ralo", "esgoto", "jogar", "joguei", "vaso"]],
        "resposta": (
            "Não. Um litro de óleo pode poluir milhares de litros de água e entope encanamentos. "
            "Guarde o óleo usado em uma garrafa PET bem fechada e leve a um ponto de coleta."
        ),
    },
    {
        "pergunta": "Como guardar o óleo de cozinha usado?",
        "grupos": [["oleo"], ["guardar", "armazenar", "garrafa", "pet", "frasco"]],
        "resposta": (
            "Espere esfriar, coe os restos de comida e guarde em garrafa PET bem fechada, sem "
            "misturar com água ou detergente. Quando encher, leve a um ponto de coleta."
        ),
    },
    {
        "pergunta": "Onde descartar remédios vencidos?",
        "grupos": [["remedio", "medicamento", "comprimido"], ["vencido", "descartar", "jogar", "joguei", "vaso", "pia", "lixo", "onde"]],
        "resposta": (
            "Não jogue no lixo comum, na pia nem no vaso. Leve à farmácia ou à unidade de saúde "
            "que tenha coletor de medicamentos vencidos, de preferência na embalagem original."
        ),
    },
    {
        "pergunta": "O que fazer se uma lâmpada quebrar?",
        "grupos": [["lampada"], ["quebrou", "quebrar", "quebrada", "quebrei", "caco", "estilhaco"]],
        "resposta": (
            "Ventile o ambiente, recolha os cacos com luvas e papel úmido (sem aspirar) e embale "
            "tudo em papelão ou jornal. Lâmpadas fluorescentes têm mercúrio: leve ao ponto de coleta."
        ),
    },
    {
        "pergunta": "Como descartar vidro quebrado?",
        "grupos": [["vidro", "espelho", "caco"], ["quebrado", "quebrar", "quebrou", "cortar", "embalar", "caco"]],
        "resposta": (
            "Embale os cacos em jornal ou papelão, identifique como 'vidro quebrado' para proteger "
            "quem manuseia e leve ao ponto de coleta. Não misture espelhos e vidros temperados com garrafas."
        ),
    },
    {
        "pergunta": "Preciso lavar as embalagens antes de descartar?",
        "grupos": [["pet", "lata", "embalagem", "garrafa", "pote", "frasco"], ["lavar", "limpar", "enxaguar", "suja", "sujo", "limpeza"]],
        "resposta": (
            "Sim, um enxágue rápido já basta: tira o resto de comida e evita mau cheiro e a "
            "contaminação de outros materiais recicláveis. Não precisa deixar impecável."
        ),
    },
    {
        "pergunta": "Devo amassar latas e garrafas?",
        "grupos": [["lata", "aluminio", "pet", "garrafa"], ["amassar", "amassada", "amassado", "espaco", "pisar"]],
        "resposta": (
            "Amassar ajuda: ocupa menos espaço no transporte e na coleta. Só garanta que a embalagem "
            "esteja vazia (e, no caso de aerossol, nunca amasse nem perfure)."
        ),
    },
    {
        "pergunta": "Como apagar meus dados ao descartar um celular ou computador antigo?",
        "grupos": [["celular", "computador", "notebook", "tablet", "eletronico", "smartphone"], ["dados", "apagar", "formatar", "senha", "informacao", "privacidade", "foto"]],
        "resposta": (
            "Faça backup, saia das suas contas e restaure o aparelho para as configurações de fábrica "
            "antes de entregar. Retire pilhas e baterias removíveis e leve o equipamento completo a um ponto de coleta de eletrônicos."
        ),
    },
    {
        "pergunta": "O que fazer com bateria estufada ou vazando?",
        "grupos": [["bateria", "celular", "notebook"], ["estufada", "estufado", "estufou", "inchada", "inchou", "vazando", "vazou"]],
        "resposta": (
            "Pare de usar e de carregar. Não perfure nem aperte. Guarde em local seco e longe do calor, "
            "separada de outros objetos, e leve logo a um ponto de coleta de baterias."
        ),
    },
    {
        "pergunta": "Tampinhas de garrafa podem ser recicladas?",
        "grupos": [["tampinha", "tampa"], ["reciclar", "plastico", "garrafa", "pet", "junto", "separada", "separar"]],
        "resposta": (
            "Sim, tampas plásticas são recicláveis. Em geral podem ir com a garrafa, mas alguns pontos "
            "pedem para separar: confira com o ponto de coleta que você usa."
        ),
    },
    {
        "pergunta": "Como encontro um ponto de coleta perto de mim?",
        "grupos": [["onde", "encontrar", "achar", "levar", "entregar", "perto", "proximo", "mapa"], ["ponto", "pontos", "coleta", "ecoponto"]],
        "resposta": (
            "Abra a página Mapa, escolha a categoria e o material e informe seu CEP ou use sua "
            "localização atual. O site mostra os pontos mais próximos, com distância e horário."
        ),
    },
    {
        "pergunta": "Para que serve este site?",
        "grupos": [["site", "plataforma", "projeto", "descartearqui", "voce"], ["funciona", "serve", "objetivo", "faz", "usar", "ajuda"]],
        "resposta": (
            "O DescarteAqui ajuda você a descobrir como descartar cada tipo de resíduo e a encontrar "
            "pontos de coleta próximos. Você também pode tirar dúvidas comigo aqui no chat."
        ),
    },
    {
        "pergunta": "Por que é importante descartar corretamente?",
        "grupos": [["descartar", "descarte", "reciclar", "reciclagem"], ["importante", "importancia", "porque", "motivo", "impacto", "adianta", "diferenca"]],
        "resposta": (
            "O descarte incorreto contamina o solo, a água e o ar, prejudica a saúde e desperdiça "
            "materiais que podem ser reaproveitados. Veja mais na página Impactos ambientais."
        ),
    },
]


def buscar_resposta(texto: str):
    """Devolve a melhor pergunta frequente para o texto, ou None. Exige 2 grupos casando."""
    presentes = palavras(texto)
    melhor, melhor_pontos = None, 0
    for item in FAQ:
        pontos = sum(1 for grupo in item["grupos"] if presentes & set(grupo))
        if pontos >= 2 and pontos > melhor_pontos:
            melhor, melhor_pontos = item, pontos
    return melhor
