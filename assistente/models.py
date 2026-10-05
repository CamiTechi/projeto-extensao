from django.db import models


class Mensagem(models.Model):
    """Histórico da conversa, isolado por sessão do navegador."""

    AUTOR_USUARIO = "usuario"
    AUTOR_ASSISTENTE = "assistente"
    AUTORES = [(AUTOR_USUARIO, "Usuário"), (AUTOR_ASSISTENTE, "Assistente")]

    session_key = models.CharField(max_length=40, db_index=True)
    autor = models.CharField(max_length=10, choices=AUTORES)
    texto = models.TextField(max_length=1000)
    criada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["criada_em", "id"]

    def __str__(self):
        return f"{self.autor}: {self.texto[:40]}"
