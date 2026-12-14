"""Orientações de descarte e cuidados por categoria (slug da Categoria).

Usado pela página "Como descartar" (US06) e pelo assistente (US20).
"""

ORIENTACOES = {
    "pilhas-e-baterias": (
        "Nunca descarte pilhas e baterias no lixo comum: elas contêm metais pesados "
        "que contaminam o solo e a água. Leve-as, mesmo descarregadas, a um ponto de "
        "coleta específico — muitos supermercados e lojas de eletrônicos aceitam."
    ),
    "lixo-eletronico": (
        "Aparelhos eletrônicos têm componentes que podem ser reaproveitados ou reciclados "
        "de forma segura. Apague seus dados antes de descartar celulares e computadores e "
        "leve o equipamento completo, com cabos, a um ponto de coleta de eletrônicos."
    ),
    "lampadas": (
        "Lâmpadas fluorescentes e de vapor de mercúrio contêm mercúrio e não podem ir para "
        "o lixo comum. Transporte-as com cuidado, inteiras, até um ponto de coleta — lojas "
        "de material de construção costumam receber esse tipo de resíduo."
    ),
    "vidro": (
        "Vidros são recicláveis, mas espelhos, vidros temperados e cacos exigem cuidado no "
        "transporte. Embale-os para evitar cortes e, se possível, separe por cor antes de "
        "levar ao ponto de coleta."
    ),
    "pet": (
        "Garrafas e potes PET são amplamente reciclados. Esvazie e, se possível, lave a "
        "embalagem antes de descartar; retirar o rótulo ajuda, mas não é obrigatório."
    ),
    "aluminio": (
        "O alumínio é um dos materiais mais reciclados do mundo. Amasse as latas para "
        "ocupar menos espaço e leve-as a um ponto de coleta ou cooperativa de reciclagem."
    ),
    "oleo-de-cozinha": (
        "Nunca jogue óleo de cozinha usado na pia: um litro pode contaminar milhares de "
        "litros de água. Guarde-o em uma garrafa PET fechada e leve a um ponto de coleta."
    ),
    "remedios-vencidos": (
        "Medicamentos vencidos não devem ir para o lixo comum nem para o vaso sanitário. "
        "Muitas farmácias e UBS têm coletores próprios para remédios vencidos ou em desuso."
    ),
}

CUIDADOS = {
    "pilhas-e-baterias": (
        "Não perfure, amasse nem queime. Guarde em um pote seco e fechado, longe do calor. "
        "Se uma bateria estiver estufada ou vazando, não use nem carregue: leve separada, "
        "sem tocar no líquido."
    ),
    "lixo-eletronico": (
        "Retire pilhas e baterias antes de entregar, apague seus dados pessoais e não "
        "desmonte o aparelho: placas e telas têm substâncias tóxicas."
    ),
    "lampadas": (
        "Não quebre a lâmpada. Embale na caixa original ou em papelão. Se quebrar, ventile o "
        "ambiente, recolha os cacos com luvas e papel úmido (sem aspirar) e leve tudo "
        "embalado ao ponto de coleta."
    ),
    "vidro": (
        "Embale cacos em jornal ou papelão e identifique como vidro quebrado. Não misture "
        "espelhos, vidro temperado e vidro de janela com garrafas e potes."
    ),
    "pet": (
        "Esvazie, enxágue e amasse a embalagem. Verifique no ponto de coleta se as tampas "
        "devem ir junto ou separadas."
    ),
    "aluminio": (
        "Esvazie e enxágue as latas antes de amassar. Embalagens de aerossol devem estar "
        "completamente vazias e nunca devem ser perfuradas."
    ),
    "oleo-de-cozinha": (
        "Espere o óleo esfriar, coe os restos de comida e guarde em garrafa PET bem fechada. "
        "Não misture com água, detergente ou outros líquidos."
    ),
    "remedios-vencidos": (
        "Mantenha o medicamento na embalagem original, se possível, e não abra cápsulas. "
        "Líquidos devem ir em frasco bem fechado. Nunca descarte na pia ou no vaso."
    ),
}


def orientacao_completa(slug: str) -> str:
    """Texto de descarte + cuidados para a categoria, ou string vazia se não houver."""
    partes = []
    if slug in ORIENTACOES:
        partes.append(ORIENTACOES[slug])
    if slug in CUIDADOS:
        partes.append("Cuidados: " + CUIDADOS[slug])
    return "\n\n".join(partes)
