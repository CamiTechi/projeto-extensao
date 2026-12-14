<<<<<<< HEAD
"""Cérebro do assistente: decide a resposta para cada mensagem do usuário.

Com a IA configurada (GEMINI_API_KEY), ela conversa e, quando o usuário descreve um
material, propõe a categoria para ele confirmar ou corrigir. Sem a IA, ou se ela falhar,
valem as regras: (1) pergunta frequente (US17); (2) material por palavras-chave (US18);
(3) mensagem de ajuda, que admite o limite e sugere o mapa ou a equipe.
"""
from dataclasses import dataclass
from typing import Optional

from residuos.orientacoes import orientacao_completa

from . import faq, ia, outros, seguranca
from .identificacao import IAIndisponivel, Identificacao, identificar_por_texto


@dataclass
class Resposta:
    texto: str
    tipo: str = "texto"  # "texto", "sugestao" ou "ajuda"
    identificacao: Optional[Identificacao] = None
    categoria: object = None  # categoria tratada na resposta (atalho "Ver pontos de coleta")
    fonte: str = "regras"     # "ia" ou "regras"


MENSAGEM_AJUDA = (
    "Ainda não sei responder isso. Você pode descrever o material (por exemplo: pilha, "
    "lâmpada, garrafa PET), enviar uma foto, procurar um ponto de coleta no mapa ou falar "
    "com a nossa equipe."
)


def texto_da_sugestao(identificacao: Identificacao, origem: str) -> str:
    alvo = identificacao.categoria.nome
    if identificacao.material:
        alvo += f" › {identificacao.material.nome}"
    abertura = "Pela foto, parece ser" if origem == "foto" else "Pela sua descrição, parece ser"
    texto = f"{abertura}: {alvo}."
    if identificacao.confianca:
        texto += f" Nível de confiança: {identificacao.confianca}."
    if identificacao.observacao:
        texto += f" {identificacao.observacao}"
    return texto + " Está correto?"


def texto_da_orientacao(categoria, material=None, corrigida=False) -> str:
    """Orientação de descarte e cuidados para a categoria (US20)."""
    alvo = categoria.nome + (f" › {material.nome}" if material else "")
    abertura = f"Certo, considerando {alvo}." if corrigida else f"Combinado! Para {alvo}:"
    corpo = orientacao_completa(categoria.slug) or "Consulte um ponto de coleta específico."
    return f"{abertura}\n\n{corpo}"


def responder_com_regras(texto: str) -> Resposta:
    """Plano B sem IA: alerta de segurança → pergunta frequente → palavras-chave → ajuda."""
    alerta = seguranca.verificar(texto)
    if alerta:
        return Resposta(texto=alerta)
    item = faq.buscar_resposta(texto)
    if item:
        return Resposta(texto=item["resposta"])
    extra = outros.buscar(texto)
    if extra:
        return Resposta(texto=extra)
    identificacao = identificar_por_texto(texto)
    if identificacao:
        return Resposta(
            texto=texto_da_sugestao(identificacao, "texto"),
            tipo="sugestao",
            identificacao=identificacao,
        )
    return Resposta(texto=MENSAGEM_AJUDA, tipo="ajuda")


def responder(texto: str, historico=(), usar_ia: bool = True) -> Resposta:
    """Resposta do assistente. Usa a IA quando está configurada; se falhar, usa as regras."""
    if usar_ia and ia.disponivel():
        try:
            r = ia.conversar(historico, texto)
        except IAIndisponivel:
            return responder_com_regras(texto)
        if r.identificacao:
            return Resposta(
                texto=r.texto,
                tipo="sugestao",
                identificacao=Identificacao(categoria=r.categoria, material=r.material),
                categoria=r.categoria,
                fonte="ia",
            )
        return Resposta(texto=r.texto, categoria=r.categoria, fonte="ia")
    return responder_com_regras(texto)
=======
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
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
