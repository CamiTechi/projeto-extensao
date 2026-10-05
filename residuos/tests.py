from django.test import TestCase
from django.urls import reverse

from .models import Categoria, Material


class CategoriasTests(TestCase):
    """US04."""

    def test_carga_inicial_tem_8_categorias_e_39_materiais(self):
        self.assertEqual(Categoria.objects.count(), 8)
        self.assertEqual(Material.objects.count(), 39)

    def test_pagina_lista_categorias_e_subcategorias(self):
        html = self.client.get(reverse("residuos:lista")).content.decode()
        for nome in ["Pilhas e Baterias", "Lixo Eletrônico", "Lâmpadas", "Vidro", "PET",
                     "Alumínio", "Óleo de cozinha", "Remédios vencidos"]:
            self.assertIn(nome, html)
        for material in Material.objects.all():
            self.assertIn(material.nome, html)

    def test_endpoint_de_materiais_por_categoria(self):
        vidro = Categoria.objects.get(nome="Vidro")
        dados = self.client.get(reverse("residuos:materiais", args=[vidro.id])).json()
        self.assertEqual(len(dados["materiais"]), 7)
        self.assertEqual(dados["materiais"][0]["nome"], "Garrafas de vidro")
