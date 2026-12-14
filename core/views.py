<<<<<<< HEAD
from django.conf import settings
=======
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
from django.contrib import messages
from django.shortcuts import redirect, render

from residuos.models import Categoria

from .forms import ContatoForm


def home(request):
    categorias = Categoria.objects.all()
<<<<<<< HEAD
    return render(request, "core/home.html", {
        "categorias": categorias,
        "centro_lat": settings.MAPA_CENTRO[0],
        "centro_lng": settings.MAPA_CENTRO[1],
        "zoom": settings.MAPA_ZOOM,
    })
=======
    return render(request, "core/home.html", {"categorias": categorias})
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b


def contato(request):
    if request.method == "POST":
        form = ContatoForm(request.POST)
        if form.is_valid():
            # Envio de e-mail fica para uma próxima etapa; por ora, confirmamos o recebimento.
            messages.success(request, "Mensagem enviada! Em breve entraremos em contato.")
            return redirect("core:contato")
    else:
        form = ContatoForm()
    return render(request, "core/contato.html", {"form": form})
