from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render

from .forms import CadastroForm, LoginForm


def cadastro(request):
    if request.user.is_authenticated:
        return redirect("core:home")
    if request.method == "POST":
        form = CadastroForm(request.POST)
        if form.is_valid():
            usuario = form.salvar()
            login(request, usuario)
            messages.success(request, "Conta criada com sucesso! Bem-vindo(a).")
            return redirect("core:home")
    else:
        form = CadastroForm()
    return render(request, "contas/cadastro.html", {"form": form})


class EntrarView(LoginView):
    form_class = LoginForm
    template_name = "contas/login.html"
    redirect_authenticated_user = True


@login_required
def visao_geral(request):
    return render(request, "contas/visao_geral.html")


@login_required
def editar_perfil(request):
    return render(request, "contas/editar_perfil.html")


@login_required
def minhas_avaliacoes(request):
    return render(request, "contas/minhas_avaliacoes.html")


@login_required
def locais_favoritos(request):
    return render(request, "contas/locais_favoritos.html")
