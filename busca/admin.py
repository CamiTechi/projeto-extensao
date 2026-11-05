from django.contrib import admin

from .models import PontoColeta

@admin.register(PontoColeta)
class PontoColetaAdmin(admin.ModelAdmin):
    list_display = ("nome", "endereco", "ativo")
    list_filter = ("ativo", "materiais__categoria")
    search_fields = ("nome", "endereco")
    filter_horizontal = ("materiais",)

# Register your models here.
