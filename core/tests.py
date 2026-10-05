import re

from django.test import TestCase
from django.urls import reverse


class NavegacaoTests(TestCase):
    """US01."""

    def test_menu_presente_e_sem_links_quebrados(self):
        html = self.client.get(reverse("core:home")).content.decode()
        for nome in ["Início", "Mapa", "Sobre Nós", "Como Descartar", "Contato"]:
            self.assertIn(nome, html)
        links = set(re.findall(r'href="(/[^"#]*)', html))
        self.assertTrue(links)
        for link in links:
            if link.startswith("/static/") or link.startswith("mailto:"):
                continue
            self.assertEqual(self.client.get(link).status_code, 200, link)

    def test_menu_em_todas_as_paginas(self):
        for nome in ["core:home", "informativo:sobre", "informativo:como_descartar",
                     "busca:mapa", "core:contato", "assistente:chat",
                     "contas:login", "contas:cadastro"]:
            html = self.client.get(reverse(nome)).content.decode()
            self.assertIn('aria-label="Navegação principal"', html, nome)


class ContatoTests(TestCase):
    """US02."""

    def test_formulario_exibido(self):
        self.assertEqual(self.client.get(reverse("core:contato")).status_code, 200)

    def test_envio_valido_mostra_confirmacao(self):
        dados = {"nome": "Ana", "email": "ana@exemplo.com", "assunto": "Dúvida",
                 "mensagem": "Como funciona o site?"}
        r = self.client.post(reverse("core:contato"), dados, follow=True)
        self.assertContains(r, "Mensagem enviada")

    def test_campos_obrigatorios(self):
        r = self.client.post(reverse("core:contato"), {})
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.context["form"].errors)
