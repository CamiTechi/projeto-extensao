from django.db import migrations
from django.utils.text import slugify

# Categorias e subcategorias definidas no documento do projeto.
DADOS = [
    ("Pilhas e Baterias", [
        "Pilhas alcalinas", "Pilhas botão", "Pilhas e baterias recarregáveis",
        "Pilhas e baterias de lítio", "Pilhas e baterias de tipo não identificado",
        "Baterias de chumbo-ácido",
    ]),
    ("Lixo Eletrônico", [
        "Celulares e tablets", "Computadores e notebooks", "Cabos, carregadores e fontes",
        "Teclados, mouses e periféricos", "Televisores e monitores",
        "Impressoras e equipamentos de escritório", "Pequenos eletroeletrônicos",
    ]),
    ("Lâmpadas", ["Fluorescentes", "LED", "Incandescentes", "Halógenas", "Vapor de mercúrio"]),
    ("Vidro", [
        "Garrafas de vidro", "Potes e frascos de vidro", "Copos de vidro",
        "Vidro plano", "Vidro temperado", "Espelhos", "Cacos",
    ]),
    ("PET", ["Garrafas PET", "Tampas plásticas", "Frascos PET", "Potes PET", "Outros"]),
    ("Alumínio", ["Latas de bebidas", "Tampas de alumínio", "Outros"]),
    ("Óleo de cozinha", ["Óleo vegetal usado"]),
    ("Remédios vencidos", [
        "Comprimidos e cápsulas", "Medicamentos líquidos", "Pomadas e cremes", "Gotas", "Outros",
    ]),
]


def carregar(apps, schema_editor):
    Categoria = apps.get_model("residuos", "Categoria")
    Material = apps.get_model("residuos", "Material")
    for i, (nome, materiais) in enumerate(DADOS, start=1):
        cat, _ = Categoria.objects.get_or_create(
            nome=nome, defaults={"slug": slugify(nome), "ordem": i}
        )
        for j, m in enumerate(materiais, start=1):
            Material.objects.get_or_create(categoria=cat, nome=m, defaults={"ordem": j})


def remover(apps, schema_editor):
    apps.get_model("residuos", "Categoria").objects.filter(
        nome__in=[n for n, _ in DADOS]
    ).delete()


class Migration(migrations.Migration):
    dependencies = [("residuos", "0001_initial")]
    operations = [migrations.RunPython(carregar, remover)]
