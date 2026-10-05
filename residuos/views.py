from django.http import JsonResponse
from django.shortcuts import render

from .models import Categoria


def lista_categorias(request):
    categorias = Categoria.objects.prefetch_related("materiais")
    return render(request, "residuos/categorias.html", {"categorias": categorias})


def materiais_da_categoria(request, categoria_id):
    """Alimenta o select dependente da busca (US08)."""
    materiais = (
        Categoria.objects.filter(pk=categoria_id)
        .values_list("materiais__id", "materiais__nome")
        .order_by("materiais__ordem", "materiais__nome")
    )
    dados = [{"id": i, "nome": n} for i, n in materiais if i is not None]
    return JsonResponse({"materiais": dados})
