from django.test import Client, TestCase
from django.urls import reverse

from .models import Mensagem


class ChatTests(TestCase):
    """US16."""

    def setUp(self):
        self.url = reverse("assistente:chat")

    def test_chat_acessivel_de_qualquer_pagina(self):
        for nome in ["core:home", "informativo:sobre", "informativo:como_descartar", "busca:mapa"]:
            html = self.client.get(reverse(nome)).content.decode()
            self.assertIn(self.url, html, nome)

    def test_enviar_pergunta_registra_no_historico(self):
        self.client.post(self.url, {"texto": "Como descartar pilhas?"})
        self.assertEqual(Mensagem.objects.filter(autor="usuario").count(), 1)
        self.assertEqual(Mensagem.objects.filter(autor="assistente").count(), 1)
        html = self.client.get(self.url).content.decode()
        self.assertIn("Como descartar pilhas?", html)

    def test_historico_mantem_ordem_da_conversa(self):
        self.client.post(self.url, {"texto": "primeira"})
        self.client.post(self.url, {"texto": "segunda"})
        html = self.client.get(self.url).content.decode()
        self.assertLess(html.index("primeira"), html.index("segunda"))

    def test_mensagem_vazia_e_rejeitada(self):
        r = self.client.post(self.url, {"texto": "   "})
        self.assertContains(r, "Digite uma mensagem antes de enviar.")
        self.assertEqual(Mensagem.objects.count(), 0)

    def test_historico_e_isolado_por_visitante(self):
        self.client.post(self.url, {"texto": "pergunta privada"})
        outro = Client()
        self.assertNotContains(outro.get(self.url), "pergunta privada")
