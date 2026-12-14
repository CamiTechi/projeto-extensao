<<<<<<< HEAD
from django.conf import settings
from django.conf.urls.static import static
=======
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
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
<<<<<<< HEAD

# Fotos de perfil (só em desenvolvimento; em produção o servidor web serve a pasta media/).
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
=======
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
