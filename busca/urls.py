from django.urls import path

from . import views

app_name = "busca"

urlpatterns = [
    path("", views.formulario, name="formulario"),
    path("resumo/", views.resumo, name="resumo"),
    path("mapa/", views.mapa, name="mapa"),
    path("api/pontos/", views.api_pontos, name="api_pontos"),
]
