"""Distância e geocodificação (CEP → coordenadas) para o mapa (US09-US12).

- Distância em linha reta pela fórmula de Haversine.
- CEP → coordenadas pela BrasilAPI v2 (que às vezes vem sem coordenadas ou responde 404 para
  um CEP que existe). Se ela não achar, o ViaCEP é consultado. Quando falta a coordenada, o
  Nominatim/OpenStreetMap acha a rua ou a cidade. O Nominatim exige User-Agent identificando a aplicação e no
  máximo 1 requisição por segundo; por isso o resultado fica em cache.
"""
import logging
import re
import time
from math import asin, cos, radians, sin, sqrt

import requests
from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger(__name__)

BRASILAPI_CEP = "https://brasilapi.com.br/api/cep/v2/{cep}"
VIACEP_CEP = "https://viacep.com.br/ws/{cep}/json/"
NOMINATIM_SEARCH = "https://nominatim.openstreetmap.org/search"
TIMEOUT = 6
CACHE_SEGUNDOS = 60 * 60 * 24 * 30
_ultima_chamada_nominatim = 0.0


class CepInvalido(Exception):
    pass


class CepNaoEncontrado(Exception):
    pass


class ServicoIndisponivel(Exception):
    pass


def distancia_km(lat1, lon1, lat2, lon2):
    """Distância em linha reta (km) entre dois pontos."""
    raio = 6371.0088
    dlat, dlon = radians(lat2 - lat1), radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 2 * raio * asin(sqrt(a))


def formatar_distancia(km):
    if km < 1:
        return f"{round(km * 1000 / 10) * 10:.0f} m"
    return f"{km:.1f}".replace(".", ",") + " km"


def normalizar_cep(cep):
    digitos = re.sub(r"\D", "", cep or "")
    if len(digitos) != 8:
        raise CepInvalido(cep)
    return digitos


def _user_agent():
    return getattr(settings, "NOMINATIM_USER_AGENT", "DescarteAqui/1.0 (projeto de extensão)")


def _nominatim(**params):
    """Consulta o Nominatim respeitando 1 requisição por segundo. Devolve (lat, lng) ou None."""
    global _ultima_chamada_nominatim
    espera = 1.0 - (time.monotonic() - _ultima_chamada_nominatim)
    if espera > 0:
        time.sleep(espera)
    _ultima_chamada_nominatim = time.monotonic()
    try:
        resposta = requests.get(
            NOMINATIM_SEARCH,
            params={"format": "jsonv2", "limit": 1, "countrycodes": "br", **params},
            headers={"User-Agent": _user_agent()},
            timeout=TIMEOUT,
        )
        resposta.raise_for_status()
        dados = resposta.json()
    except (requests.RequestException, ValueError) as erro:
        raise ServicoIndisponivel(str(erro)) from erro
    if not dados:
        return None
    return float(dados[0]["lat"]), float(dados[0]["lon"])


def _brasilapi(digitos):
    """Dados do CEP na BrasilAPI. Devolve None se ela não conhece o CEP (404)."""
    try:
        resposta = requests.get(
            BRASILAPI_CEP.format(cep=digitos), headers={"User-Agent": _user_agent()}, timeout=TIMEOUT
        )
    except requests.RequestException as erro:
        raise ServicoIndisponivel(str(erro)) from erro
    if resposta.status_code == 404:
        logger.warning("BrasilAPI não achou o CEP %s (404)", digitos)
        return None
    if resposta.status_code != 200:
        raise ServicoIndisponivel(f"BrasilAPI respondeu {resposta.status_code}")
    try:
        dados = resposta.json()
    except ValueError as erro:
        raise ServicoIndisponivel(str(erro)) from erro
    coords = ((dados.get("location") or {}).get("coordinates")) or {}
    try:
        resultado = (float(coords["latitude"]), float(coords["longitude"]))
    except (KeyError, TypeError, ValueError):
        resultado = None
    return {
        "rua": dados.get("street") or "", "bairro": dados.get("neighborhood") or "",
        "cidade": dados.get("city") or "", "uf": dados.get("state") or "", "coordenadas": resultado,
    }


def _viacep(digitos):
    """Dados do CEP no ViaCEP (sem coordenadas). Devolve None se o CEP não existe."""
    try:
        resposta = requests.get(
            VIACEP_CEP.format(cep=digitos), headers={"User-Agent": _user_agent()}, timeout=TIMEOUT
        )
    except requests.RequestException as erro:
        raise ServicoIndisponivel(str(erro)) from erro
    if resposta.status_code == 400:  # CEP em formato que o ViaCEP não aceita
        return None
    if resposta.status_code != 200:
        raise ServicoIndisponivel(f"ViaCEP respondeu {resposta.status_code}")
    try:
        dados = resposta.json()
    except ValueError as erro:
        raise ServicoIndisponivel(str(erro)) from erro
    if not isinstance(dados, dict) or dados.get("erro") in (True, "true"):
        return None
    return {
        "rua": dados.get("logradouro") or "", "bairro": dados.get("bairro") or "",
        "cidade": dados.get("localidade") or "", "uf": dados.get("uf") or "", "coordenadas": None,
    }


def coordenadas_do_cep(cep):
    """Devolve {"latitude", "longitude", "endereco", "precisao"} para o CEP.

    ``precisao`` é "rua" (coordenadas do CEP/rua) ou "cidade" (só achamos a cidade).
    Levanta CepInvalido, CepNaoEncontrado ou ServicoIndisponivel.
    """
    digitos = normalizar_cep(cep)
    chave = f"geo:cep:{digitos}"
    em_cache = cache.get(chave)
    if em_cache:
        return em_cache

    # A BrasilAPI às vezes responde 404 (ou cai) para CEPs que existem; nesse caso o ViaCEP decide.
    # "Não encontrado" só vale quando o ViaCEP confirma; se ele também falhar, o certo é dizer
    # que o serviço está indisponível, em vez de acusar o CEP de não existir.
    dados = None
    try:
        dados = _brasilapi(digitos)
    except ServicoIndisponivel as erro:
        logger.warning("BrasilAPI indisponível para o CEP %s: %s", digitos, erro)
    if dados is None:
        try:
            dados = _viacep(digitos)
        except ServicoIndisponivel as erro:
            logger.warning("ViaCEP indisponível para o CEP %s: %s", digitos, erro)
            raise
        if dados is None:
            raise CepNaoEncontrado(digitos)

    rua, bairro, cidade, uf = dados["rua"], dados["bairro"], dados["cidade"], dados["uf"]
    endereco = ", ".join(parte for parte in (rua, bairro, cidade, uf) if parte)

    resultado, precisao = dados["coordenadas"], "rua"
    if resultado is None:
        if rua:
            resultado = _nominatim(street=rua, city=cidade, state=uf)
        if resultado is None:
            resultado = _nominatim(city=cidade, state=uf)
            precisao = "cidade"
    if resultado is None:
        raise CepNaoEncontrado(digitos)

    saida = {
        "latitude": resultado[0],
        "longitude": resultado[1],
        "endereco": endereco,
        "precisao": precisao,
    }
    cache.set(chave, saida, CACHE_SEGUNDOS)
    return saida
