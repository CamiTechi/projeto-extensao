<<<<<<< HEAD
from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class PontoColeta(models.Model):
    """Local onde o cidadão pode levar resíduos para descarte/reciclagem (US28-US30)."""

    nome = models.CharField("nome", max_length=150)
    endereco = models.CharField("endereço", max_length=255)
    bairro = models.CharField("bairro", max_length=100, blank=True)
    cep = models.CharField("CEP", max_length=9, blank=True)
    latitude = models.FloatField(
        "latitude", validators=[MinValueValidator(-90), MaxValueValidator(90)]
    )
    longitude = models.FloatField(
        "longitude", validators=[MinValueValidator(-180), MaxValueValidator(180)]
    )
    horario = models.CharField("horário de funcionamento", max_length=120, blank=True)
    telefone = models.CharField("telefone", max_length=30, blank=True)
    materiais = models.ManyToManyField(
        "residuos.Material",
        related_name="pontos_coleta",
        verbose_name="materiais aceitos",
        blank=True,
    )
    ativo = models.BooleanField(
        "ativo", default=True, help_text="Desmarque para esconder o ponto do mapa."
    )
    criado_em = models.DateTimeField("criado em", auto_now_add=True)
    atualizado_em = models.DateTimeField("atualizado em", auto_now=True)

    class Meta:
        ordering = ["nome"]
        verbose_name = "ponto de coleta"
        verbose_name_plural = "pontos de coleta"

    def __str__(self):
        return self.nome


class Avaliacao(models.Model):
    """Avaliação (nota + comentário) de um usuário cadastrado sobre um ponto (US25)."""

    ponto = models.ForeignKey(PontoColeta, on_delete=models.CASCADE, related_name="avaliacoes")
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="avaliacoes"
    )
    nota = models.PositiveSmallIntegerField(
        "nota", validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comentario = models.TextField("comentário", max_length=500, blank=True)
    criada_em = models.DateTimeField(auto_now_add=True)
    atualizada_em = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-atualizada_em"]
        verbose_name = "avaliação"
        verbose_name_plural = "avaliações"
        constraints = [
            models.UniqueConstraint(fields=["ponto", "usuario"], name="uma_avaliacao_por_usuario")
        ]

    def __str__(self):
        return f"{self.usuario} → {self.ponto} ({self.nota}/5)"
=======
from django.db import models

# Create your models here.

class PontoColeta(models.Model):
    nome = models.CharField(max_length=150)
    endereco = models.CharField(max_length=255)
    cep = models.CharField(max_length=9, blank=True)
    horario = models.CharField(max_length=120, blank=True)
    telefone = models.CharField(max_length=30, blank=True)
    latitude = models.FloatField()
    longitude = models.FloatField()
    materiais = models.ManyToManyField("residuos.Material", related_name="pontos")
    ativo = models.BooleanField(default=True)
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
