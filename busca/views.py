<<<<<<< HEAD
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.db.models import Avg, Count
from django.urls import reverse
from django.utils.http import urlencode
from django.views.decorators.http import require_POST

from contas.models import Favorito, Perfil
from residuos.models import Categoria

from .forms import AvaliacaoForm, BuscaForm
from .geocodificacao import (
    CepInvalido,
    CepNaoEncontrado,
    ServicoIndisponivel,
    coordenadas_do_cep,
    distancia_km,
    formatar_distancia,
)
from .models import Avaliacao, PontoColeta


def formulario(request):
    """US08/US09: escolhe material e localização e segue para o mapa já com a busca feita."""
=======
from django.http import JsonResponse
from .geo import haversine_km
from .models import PontoColeta
from django.shortcuts import redirect, render

from residuos.models import Categoria, Material

from .forms import BuscaForm

SESSION_KEY = "busca_atual"


def formulario(request):
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
    if request.method == "POST":
        form = BuscaForm(request.POST)
        if form.is_valid():
            dados = form.cleaned_data
<<<<<<< HEAD
            params = {"categoria": dados["categoria"].id, "material": dados["material"].id}
            if dados["latitude"] is not None and dados["longitude"] is not None:
                params["lat"] = dados["latitude"]
                params["lng"] = dados["longitude"]
            else:
                params["cep"] = dados["cep"]
            return redirect(f"{reverse('busca:mapa')}?{urlencode(params)}")
=======
            request.session[SESSION_KEY] = {
                "categoria_id": dados["categoria"].id,
                "material_id": dados["material"].id,
                "cep": dados["cep"],
                "latitude": dados["latitude"],
                "longitude": dados["longitude"],
            }
            return redirect("busca:resumo")
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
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


<<<<<<< HEAD
def mapa(request):
    contexto = {
        "categorias": Categoria.objects.all(),
        "centro_lat": settings.MAPA_CENTRO[0],
        "centro_lng": settings.MAPA_CENTRO[1],
        "zoom": settings.MAPA_ZOOM,
    }
    return render(request, "busca/mapa.html", contexto)


def _numero(texto):
    try:
        return float(texto)
    except (TypeError, ValueError):
        return None


def api_pontos(request):
    """Devolve em JSON os pontos de coleta que atendem ao filtro (US10-US13).

    Parâmetros (todos opcionais): categoria, material, cep ou lat+lng, ordem
    ("proximidade", o padrão quando há localização, ou "nome").
    Com CEP ou coordenadas, cada ponto traz a distância.
    """
    categoria_id = request.GET.get("categoria", "")
    material_id = request.GET.get("material", "")
    cep = request.GET.get("cep", "").strip()
    ordem = request.GET.get("ordem", "proximidade")
    lat, lng = _numero(request.GET.get("lat")), _numero(request.GET.get("lng"))

    pontos = PontoColeta.objects.filter(ativo=True).prefetch_related("materiais")
    if material_id.isdigit():
        pontos = pontos.filter(materiais__id=material_id)
    elif categoria_id.isdigit():
        pontos = pontos.filter(materiais__categoria_id=categoria_id).distinct()

    origem = None
    aviso = ""
    if lat is not None and lng is not None:
        if not (-90 <= lat <= 90 and -180 <= lng <= 180):
            return JsonResponse({"erro": "Coordenadas de localização inválidas."}, status=400)
        origem = {"latitude": lat, "longitude": lng, "rotulo": "Sua localização atual"}
    elif cep:
        try:
            local = coordenadas_do_cep(cep)
        except CepInvalido:
            return JsonResponse({"erro": "Informe um CEP válido com 8 dígitos."}, status=400)
        except CepNaoEncontrado:
            return JsonResponse({"erro": "CEP não encontrado. Confira o número digitado."}, status=404)
        except ServicoIndisponivel:
            return JsonResponse(
                {"erro": "Não foi possível consultar o CEP agora. Tente de novo em instantes."},
                status=503,
            )
        origem = {
            "latitude": local["latitude"],
            "longitude": local["longitude"],
            "rotulo": local["endereco"] or "Local do CEP informado",
        }
        if local["precisao"] != "rua":
            aviso = (
                "Não achamos a rua exata deste CEP no mapa, então a distância foi calculada "
                f"a partir do centro da {local['precisao']}."
            )

    favoritos = set()
    if request.user.is_authenticated:
        favoritos = set(
            Favorito.objects.filter(usuario=request.user).values_list("ponto_id", flat=True)
        )

    lista = []
    for ponto in pontos:
        item = {
            "id": ponto.id,
            "nome": ponto.nome,
            "endereco": ponto.endereco,
            "bairro": ponto.bairro,
            "horario": ponto.horario,
            "telefone": ponto.telefone,
            "materiais": [m.nome for m in ponto.materiais.all()],
            "latitude": ponto.latitude,
            "longitude": ponto.longitude,
            "url": reverse("busca:detalhe", args=[ponto.id]),
            "url_favorito": reverse("contas:alternar_favorito", args=[ponto.id]),
            "favorito": ponto.id in favoritos,
            "distancia_km": None,
            "distancia_texto": "",
        }
        if origem:
            km = distancia_km(origem["latitude"], origem["longitude"], ponto.latitude, ponto.longitude)
            item["distancia_km"] = round(km, 3)
            item["distancia_texto"] = formatar_distancia(km)
        lista.append(item)

    if origem and ordem != "nome":
        lista.sort(key=lambda item: item["distancia_km"])
    else:
        lista.sort(key=lambda item: item["nome"].lower())

    return JsonResponse(
        {
            "origem": origem,
            "aviso": aviso,
            "total": len(lista),
            "logado": request.user.is_authenticated,
            "pontos": lista,
        }
    )


def _materiais_por_categoria(ponto):
    por_categoria = {}
    for material in ponto.materiais.select_related("categoria"):
        por_categoria.setdefault(material.categoria, []).append(material.nome)
    return por_categoria


def _contexto_ponto(request, ponto, form, minha_avaliacao):
    """Dados comuns da página do ponto: materiais, favorito e avaliações da comunidade."""
    avaliacoes = list(Avaliacao.objects.filter(ponto=ponto).select_related("usuario")[:20])
    publicos = set(
        Perfil.objects.filter(
            user__in=[a.usuario_id for a in avaliacoes], perfil_publico=True
        ).values_list("user_id", flat=True)
    )
    for a in avaliacoes:
        a.autor_publico = a.usuario_id in publicos
        a.eh_minha = request.user.is_authenticated and a.usuario_id == request.user.pk
    resumo = Avaliacao.objects.filter(ponto=ponto).aggregate(media=Avg("nota"), total=Count("id"))
    eh_favorito = request.user.is_authenticated and Favorito.objects.filter(
        usuario=request.user, ponto=ponto
    ).exists()
    return {
        "ponto": ponto,
        "por_categoria": _materiais_por_categoria(ponto),
        "form": form,
        "minha_avaliacao": minha_avaliacao,
        "avaliacoes": avaliacoes,
        "media": round(resumo["media"], 1) if resumo["media"] is not None else None,
        "media_inteira": round(resumo["media"]) if resumo["media"] is not None else 0,
        "total_avaliacoes": resumo["total"],
        "eh_favorito": eh_favorito,
    }


def detalhe(request, ponto_id):
    """US14: informações completas do ponto + avaliação do usuário logado (US25) e da comunidade (US26)."""
    ponto = get_object_or_404(PontoColeta, pk=ponto_id, ativo=True)
    minha_avaliacao = form = None
    if request.user.is_authenticated:
        minha_avaliacao = Avaliacao.objects.filter(ponto=ponto, usuario=request.user).first()
        form = AvaliacaoForm(instance=minha_avaliacao)
    return render(request, "busca/detalhe.html", _contexto_ponto(request, ponto, form, minha_avaliacao))


@login_required
@require_POST
def avaliar(request, ponto_id):
    ponto = get_object_or_404(PontoColeta, pk=ponto_id, ativo=True)
    existente = Avaliacao.objects.filter(ponto=ponto, usuario=request.user).first()
    form = AvaliacaoForm(request.POST, instance=existente)
    if form.is_valid():
        avaliacao = form.save(commit=False)
        avaliacao.ponto = ponto
        avaliacao.usuario = request.user
        avaliacao.save()
        messages.success(request, "Avaliação salva. Obrigado por contribuir!")
        return redirect("busca:detalhe", ponto_id=ponto.id)
    return render(request, "busca/detalhe.html", _contexto_ponto(request, ponto, form, existente), status=400)
=======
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
    
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
