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
<<<<<<< HEAD


class IconesTests(TestCase):
    """Ícones são SVG inline, nunca emoji."""

    def test_nenhum_template_usa_emoji_como_icone(self):
        import pathlib

        emoji = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2661\u2630\u2605\u2606]")
        for arquivo in pathlib.Path(__file__).resolve().parent.parent.joinpath("templates").rglob("*.html"):
            achados = emoji.findall(arquivo.read_text(encoding="utf-8"))
            self.assertEqual(achados, [], f"{arquivo.name}: {achados}")

    def test_tag_gera_svg_decorativo(self):
        from django.template import Context, Template

        html = Template("{% load icones %}{% icone 'pin' 'minha-classe' %}").render(Context())
        self.assertIn('<svg class="icone minha-classe"', html)
        self.assertIn('aria-hidden="true"', html)
        self.assertIn('fill="none"', html)

    def test_icone_preenchido(self):
        from django.template import Context, Template

        html = Template("{% load icones %}{% icone 'star' 'estrela' preenchido=True %}").render(Context())
        self.assertIn('fill="currentColor"', html)

    def test_icone_inexistente_falha_alto(self):
        from django.template import Context, Template

        with self.assertRaises(ValueError):
            Template("{% load icones %}{% icone 'nao-existe' %}").render(Context())

    def test_home_usa_svg(self):
        self.assertContains(self.client.get(reverse("core:home")), "<svg")
=======
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
