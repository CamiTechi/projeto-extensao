from django.urls import path

from . import views

app_name = "busca"

urlpatterns = [
    path("", views.formulario, name="formulario"),
<<<<<<< HEAD
    path("mapa/", views.mapa, name="mapa"),
    path("api/pontos/", views.api_pontos, name="api_pontos"),
    path("pontos/<int:ponto_id>/", views.detalhe, name="detalhe"),
    path("pontos/<int:ponto_id>/avaliar/", views.avaliar, name="avaliar"),
=======
    path("resumo/", views.resumo, name="resumo"),
    path("mapa/", views.mapa, name="mapa"),
    path("api/pontos/", views.api_pontos, name="api_pontos"),
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
]
