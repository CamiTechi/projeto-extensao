from django.test import TestCase
from django.urls import reverse

from residuos.models import Categoria


class InformativoTests(TestCase):
    def test_sobre_traz_objetivo_equipe_e_oferta_do_site(self):
        html = self.client.get(reverse("informativo:sobre")).content.decode()
        for trecho in ["Como surgiu", "Nossos objetivos", "Nossos valores",
                       "Quem somos", "O que o site oferece"]:
            self.assertIn(trecho, html)

    def test_como_descartar_lista_categorias(self):
        html = self.client.get(reverse("informativo:como_descartar")).content.decode()
        for c in Categoria.objects.all():
            self.assertIn(c.nome, html)

    def test_como_descartar_mostra_orientacao_da_categoria_escolhida(self):
        vidro = Categoria.objects.get(nome="Vidro")
        url = reverse("informativo:como_descartar") + f"?categoria={vidro.slug}"
        html = self.client.get(url).content.decode()
        self.assertIn("recicláveis", html)

    def test_cuidados_traz_dicas_gerais_e_por_material(self):
        html = self.client.get(reverse("informativo:cuidados")).content.decode()
        for trecho in ["Separe os resíduos", "Limpe quando possível",
                       "Armazene com cuidado", "Descarte no local certo"]:
            self.assertIn(trecho, html)
        for c in Categoria.objects.all():
            self.assertIn(c.nome, html)

    def test_impactos_traz_principais_impactos(self):
        html = self.client.get(reverse("informativo:impactos")).content.decode()
        for trecho in ["Contaminação do solo e da água", "Poluição do ar",
                       "Prejuízo à vida animal", "Riscos à saúde humana"]:
            self.assertIn(trecho, html)

    def test_sustentabilidade_traz_pilares_e_beneficios(self):
        html = self.client.get(reverse("informativo:sustentabilidade")).content.decode()
        for trecho in ["Ambiental", "Social", "Econômico"]:
            self.assertIn(trecho, html)
<<<<<<< HEAD


class Sprint2InformativoTests(TestCase):
    """US05 e US06: espaço informativo e orientações por categoria."""

    def test_orientacao_e_cuidados_da_categoria_escolhida(self):
        for categoria in Categoria.objects.all():
            html = self.client.get(reverse("informativo:como_descartar") + f"?categoria={categoria.slug}").content.decode()
            self.assertIn("Cuidados:", html, categoria.nome)
            self.assertIn(categoria.nome, html)

    def test_cuidados_especificos_por_material_na_pagina_de_cuidados(self):
        html = self.client.get(reverse("informativo:cuidados")).content.decode()
        self.assertIn("não desmonte", html)             # lixo eletrônico
        self.assertIn("coe os restos de comida", html)  # óleo
        for categoria in Categoria.objects.all():
            self.assertIn(categoria.nome, html)

    def test_sustentabilidade_tem_banner_pilares_beneficios_e_cta(self):
        html = self.client.get(reverse("informativo:sustentabilidade")).content.decode()
        for trecho in ['class="banner"', "Pilares da sustentabilidade", "Benefícios de um mundo mais sustentável",
                       "Você sabia?", "Encontrar ponto de coleta"]:
            self.assertIn(trecho, html)
        self.assertEqual(html.count("<div"), html.count("</div>"))  # estrutura balanceada
=======
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
