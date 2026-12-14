from django.contrib import admin

<<<<<<< HEAD
from .models import Favorito, Perfil


@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):
    list_display = ("user", "bairro", "telefone", "perfil_publico")
    list_filter = ("perfil_publico",)
    search_fields = ("user__email", "user__first_name", "bairro")


@admin.register(Favorito)
class FavoritoAdmin(admin.ModelAdmin):
    list_display = ("usuario", "ponto", "criado_em")
    search_fields = ("usuario__email", "ponto__nome")
=======
# Register your models here.
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
