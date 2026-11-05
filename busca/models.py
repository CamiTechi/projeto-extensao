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
