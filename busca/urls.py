from django.urls import path

from . import views

app_name = "busca"

urlpatterns = [
    path("", views.formulario, name="formulario"),
    path("mapa/", views.mapa, name="mapa"),
    path("api/pontos/", views.api_pontos, name="api_pontos"),
    path("pontos/<int:ponto_id>/", views.detalhe, name="detalhe"),
    path("pontos/<int:ponto_id>/avaliar/", views.avaliar, name="avaliar"),
]
