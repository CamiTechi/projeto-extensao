from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views

app_name = "contas"

urlpatterns = [
    path("cadastro/", views.cadastro, name="cadastro"),
    path("entrar/", views.EntrarView.as_view(), name="login"),
    path("sair/", LogoutView.as_view(), name="logout"),
    path("perfil/", views.visao_geral, name="visao_geral"),
    path("perfil/editar/", views.editar_perfil, name="editar_perfil"),
    path("perfil/avaliacoes/", views.minhas_avaliacoes, name="minhas_avaliacoes"),
    path("perfil/favoritos/", views.locais_favoritos, name="locais_favoritos"),
]
