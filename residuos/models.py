from django.db import models


class Categoria(models.Model):
    nome = models.CharField("nome", max_length=80, unique=True)
    slug = models.SlugField(max_length=80, unique=True)
    ordem = models.PositiveSmallIntegerField("ordem", default=0)

    class Meta:
        ordering = ["ordem", "nome"]
        verbose_name = "categoria"
        verbose_name_plural = "categorias"

    def __str__(self):
        return self.nome


class Material(models.Model):
    """Subcategoria de resíduo (ex.: Pilhas alcalinas, Garrafas PET)."""

    categoria = models.ForeignKey(
        Categoria, on_delete=models.CASCADE, related_name="materiais"
    )
    nome = models.CharField("nome", max_length=120)
    ordem = models.PositiveSmallIntegerField("ordem", default=0)

    class Meta:
        ordering = ["categoria__ordem", "ordem", "nome"]
        verbose_name = "material"
        verbose_name_plural = "materiais"
        constraints = [
            models.UniqueConstraint(
                fields=["categoria", "nome"], name="material_unico_por_categoria"
            )
        ]

    def __str__(self):
        return f"{self.categoria} / {self.nome}"
