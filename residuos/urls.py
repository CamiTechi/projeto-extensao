from django.urls import path

from . import views

app_name = "residuos"

urlpatterns = [
    path("", views.lista_categorias, name="lista"),
    path("<int:categoria_id>/materiais/", views.materiais_da_categoria, name="materiais"),
]
