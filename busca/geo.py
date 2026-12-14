import requests

from math import radians, sin, cos, asin, sqrt
from django.core.cache import cache

UA = {"User-Agent": "DescarteAqui/1.0 (camilatechi5@gmail.com)"}

def coordenadasDoCep(cep: str):
    cep = "".join(c for c in cep if c.isdigit())
    chave = f"geo:cep:{cep}"
    if (cached := cache.get(chave)):
        return cached

    r = requests.get(f"https://brasilapi.com.br/api/cep/v2/{cep}", timeout=5)
    if r.status_code != 200:
        return None
    d = r.json()
    coords = (d.get("location" or {})).get("coordinates") or {}
    if coords.get("latitude") and coords.get("longitude"):
        resultado = (float(coords["latitude"]), float(coords["longitude"]))
    else: 
        q = f'{d.get("street", "")}, {d.get("city", "")}, {d.get("state", "")}, Brasil'
        n = requests.get("https://nominatim.openstreetmap.org/search",
                         params={"q": q, "format": "jsonv2", "limit": 1},
                         headers=UA, timeout=5).json()
        if not n:
            return None
        resultado = (float(n[0]["lat"]), float(n[0]["lon"]))

        cache.set(chave, resultado, 60 * 60 * 24 * 30)
        return resultado

def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0088
    dlat, dlon = radians(lat2 - lat1), radians(lon2 - lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
    return 2 * R * asin(sqrt(a))

    