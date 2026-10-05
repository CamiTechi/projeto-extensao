from django.contrib import messages
from django.shortcuts import redirect, render

from residuos.models import Categoria

from .forms import ContatoForm


def home(request):
    categorias = Categoria.objects.all()
    return render(request, "core/home.html", {"categorias": categorias})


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
