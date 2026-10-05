from django.urls import path

from . import views

app_name = "informativo"

urlpatterns = [
    path("sobre-nos/", views.sobre, name="sobre"),
    path("como-descartar/", views.como_descartar, name="como_descartar"),
    path("cuidados-no-descarte/", views.cuidados, name="cuidados"),
    path("impactos-ambientais/", views.impactos, name="impactos"),
    path("sustentabilidade/", views.sustentabilidade, name="sustentabilidade"),
]
