"""Acesso à API do Google Gemini (generateContent), usado pelo chat e pela identificação por foto.

Só este módulo conhece o formato da API. O restante do assistente recebe texto e confere tudo
contra o banco. Qualquer falha (sem chave, rede, limite do plano gratuito, resposta bloqueada ou
vazia) vira `IAIndisponivel`, e o chat cai para o assistente por regras.
"""
import requests
from django.conf import settings

API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"
TIMEOUT_SEGUNDOS = 40


class IAIndisponivel(Exception):
    """A IA não está configurada ou não respondeu; o chat usa as regras."""


def disponivel() -> bool:
    return bool(getattr(settings, "GEMINI_API_KEY", ""))


def _url() -> str:
    modelo = str(settings.GEMINI_MODEL).strip().removeprefix("models/")
    return f"{API_BASE}/{modelo}:generateContent"


def gerar(sistema, conteudos, max_tokens: int) -> str:
    """Envia a conversa ao Gemini e devolve o texto da resposta.

    sistema: instruções de sistema (ou None).
    conteudos: lista no formato do Gemini: [{"role": "user"|"model", "parts": [...]}].
    """
    chave = getattr(settings, "GEMINI_API_KEY", "")
    if not chave:
        raise IAIndisponivel("GEMINI_API_KEY não configurada")

    configuracao = {"maxOutputTokens": max_tokens, "responseMimeType": "application/json"}
    nivel = getattr(settings, "GEMINI_THINKING_LEVEL", "")
    if nivel:  # modelos novos "pensam" antes de responder; nível baixo = mais rápido e barato
        configuracao["thinkingConfig"] = {"thinkingLevel": nivel}

    corpo = {"contents": conteudos, "generationConfig": configuracao}
    if sistema:
        corpo["systemInstruction"] = {"parts": [{"text": sistema}]}

    try:
        resposta = requests.post(
            _url(),
            # a chave vai no cabeçalho (e não na URL) para não aparecer em logs
            headers={"x-goog-api-key": chave, "content-type": "application/json"},
            json=corpo,
            timeout=TIMEOUT_SEGUNDOS,
        )
        resposta.raise_for_status()
        dados = resposta.json()
        candidatos = dados.get("candidates") or []
        if not candidatos:  # pedido bloqueado pelos filtros do Gemini, por exemplo
            raise IAIndisponivel("resposta sem candidatos")
        partes = (candidatos[0].get("content") or {}).get("parts") or []
        texto = "".join(p.get("text", "") for p in partes if not p.get("thought"))
    except (requests.RequestException, ValueError, AttributeError, TypeError) as erro:
        raise IAIndisponivel(str(erro)) from erro
    if not texto.strip():
        raise IAIndisponivel("resposta vazia")
    return texto
