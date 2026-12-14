from django.contrib import admin

<<<<<<< HEAD
from .models import Avaliacao, PontoColeta


@admin.register(PontoColeta)
class PontoColetaAdmin(admin.ModelAdmin):
    list_display = ("nome", "bairro", "horario", "ativo", "atualizado_em")
    list_filter = ("ativo", "materiais__categoria")
    search_fields = ("nome", "endereco", "bairro", "cep")
    filter_horizontal = ("materiais",)
    readonly_fields = ("criado_em", "atualizado_em")
    actions = ["ativar", "desativar"]
    fieldsets = (
        (None, {"fields": ("nome", "ativo")}),
        ("Endereço", {"fields": ("endereco", "bairro", "cep")}),
        (
            "Localização no mapa",
            {
                "fields": ("latitude", "longitude"),
                "description": (
                    "No OpenStreetMap (openstreetmap.org), clique com o botão direito no local "
                    "e escolha \"Mostrar endereço\" para ver as coordenadas. Use ponto, não "
                    "vírgula (ex.: -15.6014). Depois de salvar, confira no mapa do site se o "
                    "marcador caiu no lugar certo."
                ),
            },
        ),
        ("Atendimento", {"fields": ("horario", "telefone")}),
        ("O que este ponto recebe", {"fields": ("materiais",)}),
        ("Registro", {"fields": ("criado_em", "atualizado_em")}),
    )

    @admin.action(description="Ativar pontos selecionados")
    def ativar(self, request, queryset):
        queryset.update(ativo=True)

    @admin.action(description="Desativar pontos selecionados (somem do mapa)")
    def desativar(self, request, queryset):
        queryset.update(ativo=False)


@admin.register(Avaliacao)
class AvaliacaoAdmin(admin.ModelAdmin):
    list_display = ("ponto", "usuario", "nota", "atualizada_em")
    list_filter = ("nota",)
    search_fields = ("ponto__nome", "usuario__email", "comentario")
=======
from .models import PontoColeta

@admin.register(PontoColeta)
class PontoColetaAdmin(admin.ModelAdmin):
    list_display = ("nome", "endereco", "ativo")
    list_filter = ("ativo", "materiais__categoria")
    search_fields = ("nome", "endereco")
    filter_horizontal = ("materiais",)

# Register your models here.
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
