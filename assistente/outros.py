"""Resíduos fora das 8 categorias do site (entulho, tintas, pneus...).

Confirme periodicamente os locais citados: eles mudam.
"""
from .texto import palavras

OUTROS = [
    (("entulho", "obra", "reforma", "construcao", "demolicao", "tijolo", "concreto", "cimento",
      "gesso", "argamassa", "azulejo", "telha", "ceramica"),
     "Material de obra (entulho) não vai no lixo comum nem na calçada ou em terreno baldio.\n\n"
     "Pouca quantidade: há um ecoponto público no CPA 3 (antiga Associação dos Carroceiros), "
     "segundo reportagem da Gazeta Digital de 2025. Confirme com a prefeitura se segue aberto e qual o limite.\n\n"
     "Muita quantidade: contrate uma empresa de caçamba licenciada e peça o comprovante de destinação."),
    (("tinta", "solvente", "thinner", "verniz"),
     "Tintas e solventes não podem ir para a pia, o ralo ou o solo. Mantenha na lata fechada e consulte "
     "a loja, o fabricante ou a prefeitura sobre onde entregar."),
    (("pneu",),
     "Pneus não vão no lixo comum nem em terreno baldio. Deixe na loja onde fizer a troca ou pergunte "
     "à prefeitura pelo ponto de recebimento."),
    (("movel", "sofa", "colchao", "armario", "geladeira", "fogao"),
     "Móveis e objetos grandes não vão na coleta comum. Se estiverem em bom estado, doe. Se não, "
     "pergunte à prefeitura sobre o serviço Cata-Treco."),
    (("poda", "galho", "folha", "capim", "grama"),
     "Restos de poda não devem ser queimados nem jogados na rua. Consulte a prefeitura sobre a coleta."),
    (("organico", "compostagem", "casca"),
     "Restos de alimentos podem virar adubo em uma composteira. Sem ela, vão na coleta comum, bem fechados."),
    (("papel", "papelao", "revista"),
     "Papel e papelão limpos e secos são recicláveis: entregue a uma cooperativa ou à coleta seletiva. "
     "Papel engordurado ou higiênico vai no lixo comum."),
    (("roupa", "calcado", "sapato", "tecido"),
     "Roupas e calçados em bom estado podem ser doados a instituições ou bazares."),
]


def buscar(texto: str):
    presentes = palavras(texto)
    for termos, resposta in OUTROS:
        if presentes & set(termos):
            return resposta
    return None
