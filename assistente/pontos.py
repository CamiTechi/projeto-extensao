"""Pontos de coleta reais (do banco) que o assistente pode citar nas respostas da IA.

O servidor escolhe os pontos e calcula as distâncias; a IA só redige a resposta com esses dados.
"""
from math import asin, cos, radians, sin, sqrt

from busca.models import PontoColeta

from .identificacao import identificar_por_texto
from .texto import normalizar, palavras

MAX_PONTOS = 5
RAIO_AMBIGUIDADE_KM = 1.5  # se os pontos da referência estão mais espalhados, ela é ambígua
# Palavras de nomes de pontos que não identificam um lugar específico.
GENERICAS = {
    "ecoponto", "drogaria", "drogasil", "farmacia", "ponto", "descarte", "shopping", "lojas", "loja",
    "centro", "avenida", "atacadista", "reciclagem", "residuos", "eletroeletronicos", "eletronica",
    "materiais", "sucata", "sucatas", "projeto", "central", "servico", "paulo", "pague", "menos",
}


def distancia_km(lat1, lon1, lat2, lon2) -> float:
    a = sin(radians(lat2 - lat1) / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(radians(lon2 - lon1) / 2) ** 2
    return 12742 * asin(sqrt(a))


def _termos(ponto) -> set:
    base = normalizar(f"{ponto.nome} {ponto.bairro}")
    return {t for t in base.replace("-", " ").split() if len(t) >= 4 and t.isalnum()} - GENERICAS


def referencia(texto: str, pontos):
    """(lat, lng) do lugar citado, se algum ponto cadastrado o identifica pelo nome; senão None."""
    citadas = palavras(texto)
    melhores, maior = [], 0
    for p in pontos:
        n = len(_termos(p) & citadas)
        if n > maior:
            melhores, maior = [p], n
        elif n and n == maior:
            melhores.append(p)
    if not melhores:
        return None
    lat = sum(p.latitude for p in melhores) / len(melhores)
    lng = sum(p.longitude for p in melhores) / len(melhores)
    if any(distancia_km(lat, lng, p.latitude, p.longitude) > RAIO_AMBIGUIDADE_KM for p in melhores):
        return None
    return lat, lng


def contexto(texto: str) -> str:
    """Bloco de texto com pontos reais próximos ao lugar citado, para o prompt da IA."""
    identificacao = identificar_por_texto(texto)
    categoria = identificacao.categoria if identificacao else None
    todos = list(PontoColeta.objects.filter(ativo=True).prefetch_related("materiais__categoria"))
    ref = referencia(texto, todos)
    if not ref or not categoria:
        return ""
    candidatos = [p for p in todos if any(m.categoria_id == categoria.id for m in p.materiais.all())]
    linhas = []
    for km, p in sorted((distancia_km(*ref, p.latitude, p.longitude), p) for p in candidatos)[:MAX_PONTOS]:
        partes = [p.nome, f"{p.endereco}{', ' + p.bairro if p.bairro else ''}"]
        if p.horario:
            partes.append(f"horário: {p.horario}")
        if p.telefone:
            partes.append(f"tel: {p.telefone}")
        partes.append(f"a cerca de {km:.1f} km do lugar citado")
        linhas.append("- " + " | ".join(partes))
    if not linhas:
        return ""
    return (
        f"PONTOS PRÓXIMOS que aceitam {categoria.nome} (únicos que você pode citar, do mais perto ao mais longe):\n"
        + "\n".join(linhas)
    )