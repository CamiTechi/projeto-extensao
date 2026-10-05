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
