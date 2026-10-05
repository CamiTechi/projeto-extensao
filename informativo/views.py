from django.shortcuts import render

from residuos.models import Categoria

# Conteúdo curto e didático por categoria, usado na página "Como descartar".
ORIENTACOES = {
    "pilhas-e-baterias": (
        "Nunca descarte pilhas e baterias no lixo comum: elas contêm metais pesados "
        "que contaminam o solo e a água. Leve-as, mesmo descarregadas, a um ponto de "
        "coleta específico — muitos supermercados e lojas de eletrônicos aceitam."
    ),
    "lixo-eletronico": (
        "Aparelhos eletrônicos têm componentes que podem ser reaproveitados ou reciclados "
        "de forma segura. Apague seus dados antes de descartar celulares e computadores e "
        "leve o equipamento completo, com cabos, a um ponto de coleta de eletrônicos."
    ),
    "lampadas": (
        "Lâmpadas fluorescentes e de vapor de mercúrio contêm mercúrio e não podem ir para "
        "o lixo comum. Transporte-as com cuidado, inteiras, até um ponto de coleta — lojas "
        "de material de construção costumam receber esse tipo de resíduo."
    ),
    "vidro": (
        "Vidros são recicláveis, mas espelhos, vidros temperados e cacos exigem cuidado no "
        "transporte. Embale-os para evitar cortes e, se possível, separe por cor antes de "
        "levar ao ponto de coleta."
    ),
    "pet": (
        "Garrafas e potes PET são amplamente reciclados. Esvazie e, se possível, lave a "
        "embalagem antes de descartar; retirar o rótulo ajuda, mas não é obrigatório."
    ),
    "aluminio": (
        "O alumínio é um dos materiais mais reciclados do mundo. Amasse as latas para "
        "ocupar menos espaço e leve-as a um ponto de coleta ou cooperativa de reciclagem."
    ),
    "oleo-de-cozinha": (
        "Nunca jogue óleo de cozinha usado na pia: um litro pode contaminar milhares de "
        "litros de água. Guarde-o em uma garrafa PET fechada e leve a um ponto de coleta."
    ),
    "remedios-vencidos": (
        "Medicamentos vencidos não devem ir para o lixo comum nem para o vaso sanitário. "
        "Muitas farmácias e UBS têm coletores próprios para remédios vencidos ou em desuso."
    ),
}


def sobre(request):
    return render(request, "informativo/sobre.html")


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
    }
    return render(request, "informativo/como_descartar.html", contexto)


def cuidados(request):
    categorias = Categoria.objects.all()
    return render(request, "informativo/cuidados.html", {"categorias": categorias})


def impactos(request):
    categorias = Categoria.objects.all()
    return render(request, "informativo/impactos.html", {"categorias": categorias})


def sustentabilidade(request):
    return render(request, "informativo/sustentabilidade.html")
