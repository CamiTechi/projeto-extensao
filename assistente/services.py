"""Ponto de integração do assistente.

Na Sprint 1 o chat só registra as perguntas (US16). A resposta real
(FAQ na US17, identificação por texto na US18 e por foto na US19)
entra na Sprint 2, substituindo o corpo de ``responder``.
"""

RESPOSTA_PADRAO = (
    "Recebi sua pergunta! As respostas do assistente ainda estão em "
    "desenvolvimento. Enquanto isso, consulte as categorias de resíduos do site."
)


def responder(texto: str) -> str:
    return RESPOSTA_PADRAO
