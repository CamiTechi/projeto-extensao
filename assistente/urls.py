from django.urls import path

from . import views

app_name = "assistente"

<<<<<<< HEAD
urlpatterns = [
    path("", views.chat, name="chat"),
    path("foto/", views.enviar_foto, name="foto"),
    path("sugestoes/<int:mensagem_id>/confirmar/", views.confirmar, name="confirmar"),
    path("sugestoes/<int:mensagem_id>/corrigir/", views.corrigir, name="corrigir"),
]
=======
urlpatterns = [path("", views.chat, name="chat")]
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
