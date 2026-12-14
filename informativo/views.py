from django.shortcuts import render

from busca.models import PontoColeta
from residuos.models import Categoria, Material
from residuos.orientacoes import CUIDADOS, ORIENTACOES

from . import dados


def sobre(request):
    return render(request, "informativo/sobre.html", {
        "pontos_total": PontoColeta.objects.count(),
        "categorias_total": Categoria.objects.count(),
        "materiais_total": Material.objects.count(),
        "perguntas": dados.PERGUNTAS,
        "integrantes": dados.INTEGRANTES,
    })


def como_descartar(request):
    categorias = Categoria.objects.all()
    selecionada = None
    slug = request.GET.get("categoria")
    if slug:
        selecionada = categorias.filter(slug=slug).first()
    contexto = {
        "categorias": categorias,
        "selecionada": selecionada,
        "orientacao": ORIENTACOES.get(slug, "") if selecionada else "",
        "cuidado": CUIDADOS.get(slug, "") if selecionada else "",
    }
    return render(request, "informativo/como_descartar.html", contexto)


def cuidados(request):
    itens = [(c, CUIDADOS.get(c.slug, "")) for c in Categoria.objects.all()]
    return render(request, "informativo/cuidados.html", {"itens": itens})


def impactos(request):
    itens = [(c, dados.IMPACTOS.get(c.slug)) for c in Categoria.objects.all()]
    return render(request, "informativo/impactos.html", {"itens": itens, "mitos": dados.MITOS})


def sustentabilidade(request):
    return render(request, "informativo/sustentabilidade.html", {"cinco_rs": dados.CINCO_RS, "desafio": dados.DESAFIO})
