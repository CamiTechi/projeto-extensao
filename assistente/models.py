from django.db import models


class Mensagem(models.Model):
    """Histórico da conversa, isolado por sessão do navegador."""

    AUTOR_USUARIO = "usuario"
    AUTOR_ASSISTENTE = "assistente"
    AUTORES = [(AUTOR_USUARIO, "Usuário"), (AUTOR_ASSISTENTE, "Assistente")]

<<<<<<< HEAD
    TIPO_TEXTO = "texto"
    TIPO_SUGESTAO = "sugestao"  # categoria sugerida, aguardando confirmar/corrigir
    TIPO_AJUDA = "ajuda"        # não soube responder: mostra atalhos (contato / mapa)
    TIPOS = [(TIPO_TEXTO, "Texto"), (TIPO_SUGESTAO, "Sugestão"), (TIPO_AJUDA, "Ajuda")]

    STATUS_PENDENTE = "pendente"
    STATUS_CONFIRMADA = "confirmada"
    STATUS_CORRIGIDA = "corrigida"
    STATUS = [
        ("", "—"),
        (STATUS_PENDENTE, "Pendente"),
        (STATUS_CONFIRMADA, "Confirmada"),
        (STATUS_CORRIGIDA, "Corrigida"),
    ]

    ORIGEM_TEXTO = "texto"
    ORIGEM_FOTO = "foto"

    session_key = models.CharField(max_length=40, db_index=True)
    autor = models.CharField(max_length=10, choices=AUTORES)
    texto = models.TextField(max_length=2000)
    tipo = models.CharField(max_length=10, choices=TIPOS, default=TIPO_TEXTO)
    categoria = models.ForeignKey(
        "residuos.Categoria", null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    material = models.ForeignKey(
        "residuos.Material", null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    status = models.CharField(max_length=10, choices=STATUS, blank=True, default="")
    origem = models.CharField(max_length=5, blank=True, default="")
    confianca = models.CharField(max_length=5, blank=True, default="")
=======
    session_key = models.CharField(max_length=40, db_index=True)
    autor = models.CharField(max_length=10, choices=AUTORES)
    texto = models.TextField(max_length=1000)
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
    criada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["criada_em", "id"]

    def __str__(self):
        return f"{self.autor}: {self.texto[:40]}"
