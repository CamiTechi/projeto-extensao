<<<<<<< HEAD
from django.conf import settings
from django.db import models


class Perfil(models.Model):
    """Dados extras do usuário (o nome e o e-mail ficam no User padrão do Django)."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="perfil")
    telefone = models.CharField("telefone", max_length=20, blank=True)
    bairro = models.CharField("bairro", max_length=80, blank=True)
    bio = models.CharField("sobre você", max_length=300, blank=True)
    foto = models.ImageField("foto de perfil", upload_to="avatares/", blank=True)
    perfil_publico = models.BooleanField(
        "perfil público",
        default=False,
        help_text="Quando marcado, outras pessoas podem ver seu nome, foto, bairro e avaliações.",
    )

    def __str__(self):
        return f"Perfil de {self.user}"


def perfil_do(user) -> Perfil:
    return Perfil.objects.get_or_create(user=user)[0]


class Favorito(models.Model):
    """Ponto de coleta salvo por um usuário (lista "Locais favoritos")."""

    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="favoritos")
    ponto = models.ForeignKey("busca.PontoColeta", on_delete=models.CASCADE, related_name="favoritado_por")
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-criado_em"]
        verbose_name = "favorito"
        verbose_name_plural = "favoritos"
        constraints = [
            models.UniqueConstraint(fields=["usuario", "ponto"], name="um_favorito_por_usuario_e_ponto")
        ]

    def __str__(self):
        return f"{self.usuario} ♥ {self.ponto}"
=======
from django.db import models

# Create your models here.
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
