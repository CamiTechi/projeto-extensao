from django.http import JsonResponse
from .geo import haversine_km
from .models import PontoColeta
from django.shortcuts import redirect, render

from residuos.models import Categoria, Material

from .forms import BuscaForm

SESSION_KEY = "busca_atual"


def formulario(request):
    if request.method == "POST":
        form = BuscaForm(request.POST)
        if form.is_valid():
            dados = form.cleaned_data
            request.session[SESSION_KEY] = {
                "categoria_id": dados["categoria"].id,
                "material_id": dados["material"].id,
                "cep": dados["cep"],
                "latitude": dados["latitude"],
                "longitude": dados["longitude"],
            }
            return redirect("busca:resumo")
    else:
        inicial = {}
        categoria_id = request.GET.get("categoria")
        if categoria_id and categoria_id.isdigit():
            inicial["categoria"] = categoria_id
        material_id = request.GET.get("material")
        if material_id and material_id.isdigit():
            inicial["material"] = material_id
        form = BuscaForm(initial=inicial)
    return render(request, "busca/formulario.html", {"form": form})


def resumo(request):
    dados = request.session.get(SESSION_KEY)
    if not dados:
        return redirect("busca:formulario")
    contexto = {
        "categoria": Categoria.objects.filter(pk=dados["categoria_id"]).first(),
        "material": Material.objects.filter(pk=dados["material_id"]).first(),
        "cep": dados["cep"],
        "usa_localizacao_atual": dados["latitude"] is not None,
    }
    return render(request, "busca/resumo.html", contexto)


# Dados fictícios só para dar vida ao mockup do mapa (US10-US15 entram na Sprint 2
# com geolocalização, distância e resultados reais).
PONTOS_MOCK = [
    {"nome": "Ecodescarte Reciclagem de Eletrônicos", "endereço": "Av. Des. Antônio Quirino de Araújo, 1000 - Poção",
     "horario": "Seg. a sáb., 8h às 18h", "distancia": "1,2 km", "categorias": "Eletrônicos, Pilhas e Baterias"},
    {"nome": "Eco Ambiental", "endereço": "MT-010 (Km 07, Zona Rural)",
     "horario": "Seg. a sex., 9h às 17h", "distancia": "2,8 km", "categorias": "Construção e demolição"},
]


def mapa(request):
    return render(request, "busca/mapa.html", {"pontos": PONTOS_MOCK})

def api_pontos(request):
    lat, lng = float(request.GET["lat"]), float(request.GET["lng"])
    material_id = request.GET["material"]

    pontos = PontoColeta.objects.filter(ativo=True, materiais__id=material_id)
    resultado = []

    for p in pontos:
        km = haversine_km(lat, lng, p.latitude, p.longitude)
        resultado.append({
            "id": p.id, "nome": p.nome, "endereco": p.endereco, "horario": p.horario,
            "lat": p.latitude, "lng": p.longitude, "distancia_km": round(km, 1), 
        })
        resultado.sort(key=lambda x: x["distancia_km"])
        return JsonResponse({"pontos": resultado[:20]})
    