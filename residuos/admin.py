from django.contrib import admin

from .models import Categoria, Material


class MaterialInline(admin.TabularInline):
    model = Material
    extra = 1


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nome", "ordem")
    prepopulated_fields = {"slug": ("nome",)}
    inlines = [MaterialInline]


@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ("nome", "categoria")
    list_filter = ("categoria",)
    search_fields = ("nome",)
