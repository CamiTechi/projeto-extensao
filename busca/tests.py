from django.test import TestCase
from django.urls import reverse

from residuos.models import Categoria, Material


class BuscaTests(TestCase):
    """US08 e US09."""

    def setUp(self):
        self.vidro = Categoria.objects.get(nome="Vidro")
        self.garrafa = Material.objects.get(categoria=self.vidro, nome="Garrafas de vidro")
        self.pet = Categoria.objects.get(nome="PET")
        self.url = reverse("busca:formulario")

    def dados(self, **extra):
        base = {"categoria": self.vidro.id, "material": self.garrafa.id, "cep": "78000-000"}
        base.update(extra)
        return base

    def test_formulario_carrega(self):
        self.assertEqual(self.client.get(self.url).status_code, 200)

    def test_busca_valida_com_cep_redireciona_e_mostra_resumo(self):
        r = self.client.post(self.url, self.dados())
        self.assertRedirects(r, reverse("busca:resumo"))
        html = self.client.get(reverse("busca:resumo")).content.decode()
        self.assertIn("Vidro", html)
        self.assertIn("Garrafas de vidro", html)
        self.assertIn("78000-000", html)

    def test_cep_sem_hifen_e_normalizado(self):
        self.client.post(self.url, self.dados(cep="78000000"))
        self.assertEqual(self.client.session["busca_atual"]["cep"], "78000-000")

    def test_busca_valida_com_localizacao_atual(self):
        r = self.client.post(self.url, self.dados(cep="", latitude="-15.6", longitude="-56.1"))
        self.assertRedirects(r, reverse("busca:resumo"))
        html = self.client.get(reverse("busca:resumo")).content.decode()
        self.assertIn("Localização atual", html)

    def test_categoria_e_material_sao_obrigatorios(self):
        r = self.client.post(self.url, {"cep": "78000-000"})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Selecione a categoria do resíduo.")
        self.assertContains(r, "Selecione o material do resíduo.")

    def test_exige_localizacao(self):
        r = self.client.post(self.url, self.dados(cep=""))
        self.assertContains(r, "Informe sua localização")

    def test_cep_invalido(self):
        r = self.client.post(self.url, self.dados(cep="123"))
        self.assertContains(r, "CEP válido com 8 dígitos")

    def test_material_de_outra_categoria_e_rejeitado(self):
        r = self.client.post(self.url, self.dados(categoria=self.pet.id))
        self.assertEqual(r.status_code, 200)
        self.assertIn("material", r.context["form"].errors)

    def test_coordenadas_fora_do_intervalo(self):
        r = self.client.post(self.url, self.dados(cep="", latitude="200", longitude="-56"))
        self.assertContains(r, "Coordenadas de localização inválidas")

    def test_resumo_sem_busca_volta_ao_formulario(self):
        self.assertRedirects(self.client.get(reverse("busca:resumo")), self.url)

    def test_categoria_pre_selecionada_via_querystring(self):
        r = self.client.get(self.url + f"?categoria={self.vidro.id}")
        self.assertContains(r, f'value="{self.vidro.id}" selected')


class MapaTests(TestCase):
    """US10-US15 — prévia visual do mapa (sem geolocalização/distância real nesta sprint)."""

    def test_mapa_carrega_com_pontos_de_exemplo(self):
        r = self.client.get(reverse("busca:mapa"))
        self.assertContains(r, "Pontos de coleta próximos")
        self.assertContains(r, "Ecoponto Vila Verde")
