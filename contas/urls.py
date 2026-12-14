<<<<<<< HEAD
from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy
=======
from django.contrib.auth.views import LogoutView
from django.urls import path
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b

from . import views

app_name = "contas"

urlpatterns = [
    path("cadastro/", views.cadastro, name="cadastro"),
    path("entrar/", views.EntrarView.as_view(), name="login"),
<<<<<<< HEAD
    path("sair/", auth_views.LogoutView.as_view(), name="logout"),
    path("perfil/", views.visao_geral, name="visao_geral"),
    path("perfil/editar/", views.editar_perfil, name="editar_perfil"),
    path("perfil/senha/", views.alterar_senha, name="alterar_senha"),
    path("perfil/avaliacoes/", views.minhas_avaliacoes, name="minhas_avaliacoes"),
    path("perfil/favoritos/", views.locais_favoritos, name="locais_favoritos"),
    path("perfil/excluir/", views.excluir_conta, name="excluir_conta"),
    path("favoritos/<int:ponto_id>/alternar/", views.alternar_favorito, name="alternar_favorito"),
    path("usuarios/<int:usuario_id>/", views.perfil_publico, name="perfil_publico"),
    # Recuperação de senha por e-mail (US24)
    path(
        "recuperar-senha/",
        auth_views.PasswordResetView.as_view(
            template_name="contas/recuperar_senha.html",
            email_template_name="contas/email_recuperar_senha.txt",
            subject_template_name="contas/assunto_recuperar_senha.txt",
            success_url=reverse_lazy("contas:recuperar_senha_enviado"),
        ),
        name="recuperar_senha",
    ),
    path(
        "recuperar-senha/enviado/",
        auth_views.PasswordResetDoneView.as_view(template_name="contas/recuperar_senha_enviado.html"),
        name="recuperar_senha_enviado",
    ),
    path(
        "recuperar-senha/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="contas/recuperar_senha_confirmar.html",
            success_url=reverse_lazy("contas:recuperar_senha_concluido"),
        ),
        name="recuperar_senha_confirmar",
    ),
    path(
        "recuperar-senha/concluido/",
        auth_views.PasswordResetCompleteView.as_view(template_name="contas/recuperar_senha_concluido.html"),
        name="recuperar_senha_concluido",
    ),
=======
    path("sair/", LogoutView.as_view(), name="logout"),
    path("perfil/", views.visao_geral, name="visao_geral"),
    path("perfil/editar/", views.editar_perfil, name="editar_perfil"),
    path("perfil/avaliacoes/", views.minhas_avaliacoes, name="minhas_avaliacoes"),
    path("perfil/favoritos/", views.locais_favoritos, name="locais_favoritos"),
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
]
