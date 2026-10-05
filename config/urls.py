from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("core.urls")),
    path("categorias/", include("residuos.urls")),
    path("busca/", include("busca.urls")),
    path("assistente/", include("assistente.urls")),
    path("contas/", include("contas.urls")),
    path("", include("informativo.urls")),
]
