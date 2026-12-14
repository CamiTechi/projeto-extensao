"""Normalização de texto para comparar palavras sem acento, maiúscula ou plural."""
import re
import unicodedata


def normalizar(texto: str) -> str:
    sem_acento = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in sem_acento if unicodedata.category(c) != "Mn")


def variantes(palavra: str) -> set:
    """A palavra e suas formas sem plural ('lampadas' → 'lampada', 'celulares' → 'celular')."""
    formas = {palavra}
    if len(palavra) > 3 and palavra.endswith("s"):
        formas.add(palavra[:-1])
    if len(palavra) > 4 and palavra.endswith("es"):
        formas.add(palavra[:-2])
    # plurais irregulares: embalagens → embalagem, materiais → material, recarregáveis → recarregável
    for plural, singular in (("ns", "m"), ("ais", "al"), ("eis", "el"), ("ois", "ol"), ("oes", "ao")):
        if len(palavra) > len(plural) + 2 and palavra.endswith(plural):
            formas.add(palavra[: -len(plural)] + singular)
    return formas


def palavras(texto: str) -> set:
    """Conjunto de palavras do texto (normalizadas) já com as variantes de plural."""
    resultado = set()
    for token in re.findall(r"[a-z0-9]+", normalizar(texto)):
        resultado |= variantes(token)
    return resultado
