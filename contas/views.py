from django.contrib import messages
<<<<<<< HEAD
from django.contrib.auth import get_user_model, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.views import LoginView
from django.db.models import Avg, Count
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from busca.models import Avaliacao, PontoColeta

from .forms import CadastroForm, EditarPerfilForm, ExcluirContaForm, LoginForm
from .models import Favorito, perfil_do

User = get_user_model()
=======
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render

from .forms import CadastroForm, LoginForm
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b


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
<<<<<<< HEAD
    perfil = perfil_do(request.user)
    contexto = {
        "perfil": perfil,
        "total_avaliacoes": Avaliacao.objects.filter(usuario=request.user).count(),
        "total_favoritos": Favorito.objects.filter(usuario=request.user, ponto__ativo=True).count(),
    }
    return render(request, "contas/visao_geral.html", contexto)
=======
    return render(request, "contas/visao_geral.html")
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b


@login_required
def editar_perfil(request):
<<<<<<< HEAD
    perfil = perfil_do(request.user)
    if request.method == "POST":
        form = EditarPerfilForm(request.POST, request.FILES, usuario=request.user)
        if form.is_valid():
            form.salvar()
            update_session_auth_hash(request, request.user)  # mantém a sessão se o e-mail mudou
            messages.success(request, "Dados atualizados com sucesso.")
            return redirect("contas:editar_perfil")
    else:
        form = EditarPerfilForm(
            usuario=request.user,
            initial={
                "nome": request.user.first_name,
                "email": request.user.email,
                "telefone": perfil.telefone,
                "bairro": perfil.bairro,
                "bio": perfil.bio,
                "perfil_publico": perfil.perfil_publico,
            },
        )
    return render(request, "contas/editar_perfil.html", {"form": form, "perfil": perfil})


@login_required
def alterar_senha(request):
    if request.method == "POST":
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            usuario = form.save()
            update_session_auth_hash(request, usuario)  # não derruba a sessão atual
            messages.success(request, "Senha alterada com sucesso.")
            return redirect("contas:editar_perfil")
    else:
        form = PasswordChangeForm(request.user)
    return render(request, "contas/alterar_senha.html", {"form": form})


@login_required
def excluir_conta(request):
    """Apaga a conta, as avaliações e os favoritos da pessoa (exige a senha)."""
    if request.method == "POST":
        form = ExcluirContaForm(request.POST, usuario=request.user)
        if form.is_valid():
            usuario = request.user
            perfil = perfil_do(usuario)
            perfil.foto.delete(save=False)
            logout(request)
            usuario.delete()
            messages.success(request, "Sua conta foi excluída. Obrigado por ter participado.")
            return redirect("core:home")
    else:
        form = ExcluirContaForm(usuario=request.user)
    return render(request, "contas/excluir_conta.html", {"form": form})
=======
    return render(request, "contas/editar_perfil.html")
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b


@login_required
def minhas_avaliacoes(request):
<<<<<<< HEAD
    avaliacoes = Avaliacao.objects.filter(usuario=request.user).select_related("ponto")
    return render(request, "contas/minhas_avaliacoes.html", {"avaliacoes": avaliacoes})


ORDENS_FAVORITOS = {
    "recentes": ("-criado_em",),
    "nome": ("ponto__nome",),
    "nota": ("-media", "ponto__nome"),
}
=======
    return render(request, "contas/minhas_avaliacoes.html")
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b


@login_required
def locais_favoritos(request):
<<<<<<< HEAD
    ordem = request.GET.get("ordem", "recentes")
    if ordem not in ORDENS_FAVORITOS:
        ordem = "recentes"
    favoritos = (
        Favorito.objects.filter(usuario=request.user, ponto__ativo=True)
        .select_related("ponto")
        .prefetch_related("ponto__materiais__categoria")
        .annotate(media=Avg("ponto__avaliacoes__nota"), total_avaliacoes=Count("ponto__avaliacoes"))
        .order_by(*ORDENS_FAVORITOS[ordem])
    )
    itens = []
    for favorito in favoritos:
        categorias = sorted({m.categoria.nome for m in favorito.ponto.materiais.all()})
        itens.append(
            {
                "favorito": favorito,
                "ponto": favorito.ponto,
                "categorias": ", ".join(categorias),
                "media": round(favorito.media, 1) if favorito.media is not None else None,
                "total_avaliacoes": favorito.total_avaliacoes,
            }
        )
    return render(request, "contas/locais_favoritos.html", {"itens": itens, "ordem": ordem})


@login_required
@require_POST
def alternar_favorito(request, ponto_id):
    """Salva ou remove um ponto dos favoritos. Responde JSON quando chamado pelo mapa (fetch)."""
    ponto = get_object_or_404(PontoColeta, pk=ponto_id, ativo=True)
    favorito, criado = Favorito.objects.get_or_create(usuario=request.user, ponto=ponto)
    if not criado:
        favorito.delete()
    if request.headers.get("X-Requested-With") == "fetch":
        return JsonResponse({"favorito": criado})
    messages.success(
        request,
        f"{ponto.nome} foi salvo nos seus favoritos." if criado else f"{ponto.nome} saiu dos seus favoritos.",
    )
    destino = request.POST.get("next", "")
    if not url_has_allowed_host_and_scheme(destino, allowed_hosts={request.get_host()}):
        destino = reverse("busca:detalhe", args=[ponto.id])
    return redirect(destino)


def perfil_publico(request, usuario_id):
    """Perfil que outras pessoas veem (nunca mostra e-mail nem telefone)."""
    pessoa = get_object_or_404(User, pk=usuario_id, is_active=True)
    perfil = perfil_do(pessoa)
    eh_dono = request.user.is_authenticated and request.user.pk == pessoa.pk
    if not perfil.perfil_publico and not eh_dono:
        raise Http404("Perfil privado")
    avaliacoes = Avaliacao.objects.filter(usuario=pessoa, ponto__ativo=True).select_related("ponto")
    contexto = {
        "pessoa": pessoa,
        "perfil": perfil,
        "eh_dono": eh_dono,
        "avaliacoes": avaliacoes,
    }
    return render(request, "contas/perfil_publico.html", contexto)
=======
    return render(request, "contas/locais_favoritos.html")
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
