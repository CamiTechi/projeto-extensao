from io import StringIO
from unittest.mock import MagicMock, patch

import requests
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils.http import urlencode

from residuos.models import Categoria, Material

from . import geocodificacao as geo
from .models import Avaliacao, PontoColeta

User = get_user_model()


def criar_ponto(nome="Ecoponto A", lat=-15.60, lng=-56.10, materiais=(), **extras):
    ponto = PontoColeta.objects.create(
        nome=nome, endereco="Rua Teste, 1", latitude=lat, longitude=lng, **extras
    )
    ponto.materiais.set(Material.objects.filter(nome__in=materiais))
    return ponto


def resposta_http(status=200, dados=None):
    resposta = MagicMock()
    resposta.status_code = status
    resposta.json.return_value = dados if dados is not None else {}
    return resposta


class FormularioBuscaTests(TestCase):
    """US08 e US09: escolher material e localização; o formulário leva ao mapa já filtrado."""

    def setUp(self):
        self.vidro = Categoria.objects.get(nome="Vidro")
        self.garrafa = Material.objects.get(categoria=self.vidro, nome="Garrafas de vidro")
        self.pet = Categoria.objects.get(nome="PET")
        self.url = reverse("busca:formulario")

    def dados(self, **extra):
        base = {"categoria": self.vidro.id, "material": self.garrafa.id, "cep": "78000-000"}
        base.update(extra)
        return base

    def esperado(self, **params):
        return f"{reverse('busca:mapa')}?{urlencode(params)}"

    def test_formulario_carrega(self):
        self.assertEqual(self.client.get(self.url).status_code, 200)

    def test_busca_valida_com_cep_vai_para_o_mapa(self):
        r = self.client.post(self.url, self.dados())
        self.assertRedirects(
            r, self.esperado(categoria=self.vidro.id, material=self.garrafa.id, cep="78000-000"),
            fetch_redirect_response=False,
        )

    def test_cep_sem_hifen_e_normalizado(self):
        r = self.client.post(self.url, self.dados(cep="78000000"))
        self.assertIn("cep=78000-000", r["Location"])

    def test_busca_valida_com_localizacao_atual(self):
        r = self.client.post(self.url, self.dados(cep="", latitude="-15.6", longitude="-56.1"))
        self.assertIn("lat=-15.6", r["Location"])
        self.assertIn("lng=-56.1", r["Location"])
        self.assertNotIn("cep=", r["Location"])

    def test_categoria_e_material_sao_obrigatorios(self):
        r = self.client.post(self.url, {"cep": "78000-000"})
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
        self.assertIn("material", r.context["form"].errors)

    def test_coordenadas_fora_do_intervalo(self):
        r = self.client.post(self.url, self.dados(cep="", latitude="200", longitude="-56"))
        self.assertContains(r, "Coordenadas de localização inválidas")

    def test_categoria_pre_selecionada_via_querystring(self):
        r = self.client.get(self.url + f"?categoria={self.vidro.id}")
        self.assertContains(r, f'value="{self.vidro.id}" selected')


class GeocodificacaoTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_distancia_de_um_grau_de_longitude_no_equador(self):
        self.assertAlmostEqual(geo.distancia_km(0, 0, 0, 1), 111.2, places=1)

    def test_distancia_entre_o_mesmo_ponto_e_zero(self):
        self.assertEqual(geo.distancia_km(-15.6, -56.1, -15.6, -56.1), 0)

    def test_formatacao_da_distancia(self):
        self.assertEqual(geo.formatar_distancia(0.5), "500 m")
        self.assertEqual(geo.formatar_distancia(0.047), "50 m")
        self.assertEqual(geo.formatar_distancia(1.234), "1,2 km")
        self.assertEqual(geo.formatar_distancia(12.0), "12,0 km")

    def test_cep_invalido(self):
        for cep in ("", "123", "abcdefgh", "1234567890"):
            with self.assertRaises(geo.CepInvalido):
                geo.normalizar_cep(cep)

    def test_cep_com_coordenadas_na_brasilapi(self):
        dados = {
            "street": "Rua A", "neighborhood": "Centro", "city": "Cuiabá", "state": "MT",
            "location": {"coordinates": {"latitude": "-15.6", "longitude": "-56.1"}},
        }
        with patch("busca.geocodificacao.requests.get", return_value=resposta_http(200, dados)) as get:
            r = geo.coordenadas_do_cep("78000-000")
        self.assertEqual((r["latitude"], r["longitude"]), (-15.6, -56.1))
        self.assertEqual(r["precisao"], "rua")
        self.assertIn("Rua A", r["endereco"])
        self.assertIn("78000000", get.call_args.args[0])

    def test_cep_sem_coordenadas_usa_o_nominatim(self):
        brasilapi = resposta_http(200, {"street": "Rua A", "city": "Cuiabá", "state": "MT", "location": {}})
        nominatim = resposta_http(200, [{"lat": "-15.61", "lon": "-56.09"}])
        with patch("busca.geocodificacao.time.sleep"), patch(
            "busca.geocodificacao.requests.get", side_effect=[brasilapi, nominatim]
        ) as get:
            r = geo.coordenadas_do_cep("78000000")
        self.assertEqual((r["latitude"], r["longitude"]), (-15.61, -56.09))
        self.assertEqual(r["precisao"], "rua")
        self.assertIn("User-Agent", get.call_args_list[1].kwargs["headers"])

    def test_sem_a_rua_cai_para_o_centro_da_cidade(self):
        brasilapi = resposta_http(200, {"street": "Rua A", "city": "Cuiabá", "state": "MT"})
        nada = resposta_http(200, [])
        cidade = resposta_http(200, [{"lat": "-15.6", "lon": "-56.1"}])
        with patch("busca.geocodificacao.time.sleep"), patch(
            "busca.geocodificacao.requests.get", side_effect=[brasilapi, nada, cidade]
        ):
            r = geo.coordenadas_do_cep("78000000")
        self.assertEqual(r["precisao"], "cidade")

    def test_cep_inexistente_nos_dois_servicos(self):
        brasilapi = resposta_http(404)
        viacep = resposta_http(200, {"erro": "true"})
        with patch("busca.geocodificacao.requests.get", side_effect=[brasilapi, viacep]):
            with self.assertRaises(geo.CepNaoEncontrado):
                geo.coordenadas_do_cep("00000000")

    def test_brasilapi_404_mas_viacep_conhece_o_cep(self):
        brasilapi = resposta_http(404)
        viacep = resposta_http(200, {"logradouro": "Avenida Itália", "bairro": "Jardim Itália",
                                     "localidade": "Cuiabá", "uf": "MT"})
        nominatim = resposta_http(200, [{"lat": "-15.596", "lon": "-56.097"}])
        with patch("busca.geocodificacao.time.sleep"), patch(
            "busca.geocodificacao.requests.get", side_effect=[brasilapi, viacep, nominatim]
        ):
            r = geo.coordenadas_do_cep("78060-755")
        self.assertEqual((r["latitude"], r["longitude"]), (-15.596, -56.097))
        self.assertEqual(r["precisao"], "rua")
        self.assertIn("Avenida Itália", r["endereco"])

    def test_brasilapi_fora_do_ar_mas_viacep_responde(self):
        viacep = resposta_http(200, {"logradouro": "", "localidade": "Cuiabá", "uf": "MT"})
        cidade = resposta_http(200, [{"lat": "-15.6", "lon": "-56.1"}])
        with patch("busca.geocodificacao.time.sleep"), patch(
            "busca.geocodificacao.requests.get", side_effect=[requests.ConnectionError(), viacep, cidade]
        ):
            r = geo.coordenadas_do_cep("78000000")
        self.assertEqual(r["precisao"], "cidade")

    def test_brasilapi_404_e_viacep_fora_do_ar_nao_acusa_cep_inexistente(self):
        with patch("busca.geocodificacao.requests.get", side_effect=[resposta_http(404), requests.Timeout()]):
            with self.assertRaises(geo.ServicoIndisponivel):
                geo.coordenadas_do_cep("78060755")

    def test_servico_fora_do_ar(self):
        with patch("busca.geocodificacao.requests.get", side_effect=requests.ConnectionError):
            with self.assertRaises(geo.ServicoIndisponivel):
                geo.coordenadas_do_cep("78000000")
        with patch("busca.geocodificacao.requests.get", return_value=resposta_http(500)):
            with self.assertRaises(geo.ServicoIndisponivel):
                geo.coordenadas_do_cep("78000000")

    def test_resultado_fica_em_cache(self):
        dados = {"location": {"coordinates": {"latitude": "-15.6", "longitude": "-56.1"}}}
        with patch("busca.geocodificacao.requests.get", return_value=resposta_http(200, dados)) as get:
            geo.coordenadas_do_cep("78000-000")
            geo.coordenadas_do_cep("78000000")
        self.assertEqual(get.call_count, 1)


class ApiPontosTests(TestCase):
    """US10 a US13."""

    def setUp(self):
        cache.clear()
        self.url = reverse("busca:api_pontos")
        self.perto = criar_ponto("Perto", -15.600, -56.100, ["Garrafas PET", "Latas de bebidas"])
        self.longe = criar_ponto("Longe", -15.700, -56.200, ["Garrafas PET"])
        self.eletronico = criar_ponto("Eletrônicos", -15.610, -56.110, ["Celulares e tablets"])
        self.pet = Material.objects.get(nome="Garrafas PET")
        self.lata = Material.objects.get(nome="Latas de bebidas")

    def nomes(self, resposta):
        return [p["nome"] for p in resposta.json()["pontos"]]

    def test_filtra_pelo_material(self):
        r = self.client.get(self.url, {"material": self.pet.id})
        self.assertEqual(sorted(self.nomes(r)), ["Longe", "Perto"])
        r = self.client.get(self.url, {"material": self.lata.id})
        self.assertEqual(self.nomes(r), ["Perto"])

    def test_filtra_pela_categoria(self):
        r = self.client.get(self.url, {"categoria": Categoria.objects.get(nome="Lixo Eletrônico").id})
        self.assertEqual(self.nomes(r), ["Eletrônicos"])

    def test_sem_filtro_devolve_todos_os_ativos(self):
        self.assertEqual(self.client.get(self.url).json()["total"], 3)

    def test_nenhum_ponto_para_material_sem_cadastro(self):
        r = self.client.get(self.url, {"material": Material.objects.get(nome="Vidro plano").id})
        self.assertEqual(r.json()["pontos"], [])

    def test_ponto_inativo_nao_aparece(self):
        self.longe.ativo = False
        self.longe.save()
        r = self.client.get(self.url, {"material": self.pet.id})
        self.assertEqual(self.nomes(r), ["Perto"])

    def test_distancia_e_ordem_por_proximidade_com_coordenadas(self):
        r = self.client.get(self.url, {"material": self.pet.id, "lat": "-15.601", "lng": "-56.101"})
        pontos = r.json()["pontos"]
        self.assertEqual([p["nome"] for p in pontos], ["Perto", "Longe"])
        self.assertLess(pontos[0]["distancia_km"], pontos[1]["distancia_km"])
        self.assertTrue(pontos[0]["distancia_texto"])
        self.assertEqual(r.json()["origem"]["latitude"], -15.601)

    def test_usuario_pode_reordenar_por_nome(self):
        r = self.client.get(self.url, {"material": self.pet.id, "lat": "-15.601", "lng": "-56.101", "ordem": "nome"})
        self.assertEqual(self.nomes(r), ["Longe", "Perto"])
        self.assertIsNotNone(r.json()["pontos"][0]["distancia_km"])

    def test_sem_localizacao_nao_ha_distancia_e_ordena_por_nome(self):
        r = self.client.get(self.url, {"material": self.pet.id})
        self.assertEqual(self.nomes(r), ["Longe", "Perto"])
        self.assertIsNone(r.json()["pontos"][0]["distancia_km"])
        self.assertIsNone(r.json()["origem"])

    def test_cep_vira_coordenadas(self):
        local = {"latitude": -15.601, "longitude": -56.101, "endereco": "Rua X, Cuiabá", "precisao": "rua"}
        with patch("busca.views.coordenadas_do_cep", return_value=local):
            r = self.client.get(self.url, {"material": self.pet.id, "cep": "78000-000"})
        self.assertEqual(self.nomes(r), ["Perto", "Longe"])
        self.assertEqual(r.json()["origem"]["rotulo"], "Rua X, Cuiabá")
        self.assertEqual(r.json()["aviso"], "")

    def test_cep_so_com_a_cidade_traz_aviso(self):
        local = {"latitude": -15.6, "longitude": -56.1, "endereco": "", "precisao": "cidade"}
        with patch("busca.views.coordenadas_do_cep", return_value=local):
            r = self.client.get(self.url, {"cep": "78000-000"})
        self.assertIn("centro da cidade", r.json()["aviso"])

    def test_erros_de_cep(self):
        casos = [(geo.CepInvalido, 400), (geo.CepNaoEncontrado, 404), (geo.ServicoIndisponivel, 503)]
        for excecao, status in casos:
            with patch("busca.views.coordenadas_do_cep", side_effect=excecao):
                r = self.client.get(self.url, {"cep": "78000-000"})
            self.assertEqual(r.status_code, status)
            self.assertIn("erro", r.json())

    def test_coordenadas_invalidas(self):
        self.assertEqual(self.client.get(self.url, {"lat": "200", "lng": "10"}).status_code, 400)

    def test_coordenadas_nao_numericas_sao_ignoradas(self):
        r = self.client.get(self.url, {"lat": "abc", "lng": "def"})
        self.assertEqual(r.status_code, 200)
        self.assertIsNone(r.json()["origem"])

    def test_resposta_traz_dados_para_o_mapa_e_a_lista(self):
        self.perto.horario = "Seg. a sex., 8h às 17h"
        self.perto.telefone = "(65) 0000-0000"
        self.perto.save()
        ponto = self.client.get(self.url, {"material": self.lata.id}).json()["pontos"][0]
        self.assertEqual(ponto["horario"], "Seg. a sex., 8h às 17h")
        self.assertEqual(ponto["telefone"], "(65) 0000-0000")
        self.assertEqual(sorted(ponto["materiais"]), ["Garrafas PET", "Latas de bebidas"])
        self.assertEqual(ponto["url"], reverse("busca:detalhe", args=[self.perto.id]))


class MapaTests(TestCase):
    def test_pagina_do_mapa(self):
        r = self.client.get(reverse("busca:mapa"))
        self.assertContains(r, 'id="mapa-pontos"')
        self.assertContains(r, "vendor/leaflet/leaflet.js")
        self.assertContains(r, "js/mapa.js")
        self.assertContains(r, "Ordenar por")
        for categoria in Categoria.objects.all():
            self.assertContains(r, categoria.nome)


class DetalheTests(TestCase):
    """US14."""

    def setUp(self):
        self.ponto = criar_ponto(
            "Ecoponto Completo", materiais=["Garrafas PET", "Pilhas alcalinas"],
            horario="Seg. a sex., 8h às 17h", telefone="(65) 1234-5678", bairro="Centro",
        )

    def test_mostra_as_informacoes_completas(self):
        html = self.client.get(reverse("busca:detalhe", args=[self.ponto.id])).content.decode()
        for trecho in ["Ecoponto Completo", "Rua Teste, 1", "Centro", "Seg. a sex., 8h às 17h",
                       "(65) 1234-5678", "Garrafas PET", "Pilhas alcalinas", "PET", "Pilhas e Baterias"]:
            self.assertIn(trecho, html)

    def test_ponto_inativo_da_404(self):
        self.ponto.ativo = False
        self.ponto.save()
        self.assertEqual(self.client.get(reverse("busca:detalhe", args=[self.ponto.id])).status_code, 404)

    def test_visitante_ve_convite_para_entrar(self):
        r = self.client.get(reverse("busca:detalhe", args=[self.ponto.id]))
        self.assertContains(r, "para avaliar e comentar")
        self.assertNotContains(r, "Enviar avaliação")


class AvaliacaoTests(TestCase):
    """US25."""

    def setUp(self):
        self.ponto = criar_ponto("Ecoponto")
        self.usuario = User.objects.create_user("ana@exemplo.com", "ana@exemplo.com", "S3nh@-forte-2026")
        self.url = reverse("busca:avaliar", args=[self.ponto.id])

    def test_exige_login(self):
        r = self.client.post(self.url, {"nota": 5})
        self.assertRedirects(r, f"{reverse('contas:login')}?next={self.url}")
        self.assertEqual(Avaliacao.objects.count(), 0)

    def test_usuario_logado_ve_o_formulario(self):
        self.client.force_login(self.usuario)
        self.assertContains(self.client.get(reverse("busca:detalhe", args=[self.ponto.id])), "Enviar avaliação")

    def test_avalia_com_nota_e_comentario(self):
        self.client.force_login(self.usuario)
        r = self.client.post(self.url, {"nota": 4, "comentario": "  Atendimento rápido.  "}, follow=True)
        self.assertContains(r, "Avaliação salva")
        a = Avaliacao.objects.get()
        self.assertEqual((a.nota, a.comentario, a.usuario, a.ponto), (4, "Atendimento rápido.", self.usuario, self.ponto))

    def test_comentario_e_opcional(self):
        self.client.force_login(self.usuario)
        self.client.post(self.url, {"nota": 5})
        self.assertEqual(Avaliacao.objects.get().comentario, "")

    def test_nova_avaliacao_atualiza_a_anterior(self):
        self.client.force_login(self.usuario)
        self.client.post(self.url, {"nota": 2, "comentario": "Fechado."})
        self.assertContains(self.client.get(reverse("busca:detalhe", args=[self.ponto.id])), "Atualizar avaliação")
        self.client.post(self.url, {"nota": 5, "comentario": "Abriu!"})
        self.assertEqual(Avaliacao.objects.count(), 1)
        self.assertEqual(Avaliacao.objects.get().nota, 5)

    def test_nota_obrigatoria_e_no_intervalo(self):
        self.client.force_login(self.usuario)
        for dados in ({}, {"nota": 0}, {"nota": 6}, {"nota": "x"}):
            self.assertEqual(self.client.post(self.url, dados).status_code, 400, dados)
        self.assertEqual(Avaliacao.objects.count(), 0)

    def test_comentario_muito_longo(self):
        self.client.force_login(self.usuario)
        self.assertEqual(self.client.post(self.url, {"nota": 3, "comentario": "x" * 501}).status_code, 400)

    def test_nao_avalia_ponto_inativo(self):
        self.ponto.ativo = False
        self.ponto.save()
        self.client.force_login(self.usuario)
        self.assertEqual(self.client.post(self.url, {"nota": 5}).status_code, 404)

    def test_so_aceita_post(self):
        self.client.force_login(self.usuario)
        self.assertEqual(self.client.get(self.url).status_code, 405)

    def test_html_do_comentario_e_escapado(self):
        self.client.force_login(self.usuario)
        self.client.post(self.url, {"nota": 5, "comentario": "<script>alert(1)</script>"})
        r = self.client.get(reverse("contas:minhas_avaliacoes"))
        self.assertNotContains(r, "<script>alert(1)</script>")
        self.assertContains(r, "&lt;script&gt;")


class GerenciarPontosNoAdminTests(TestCase):
    """US28, US29 e US30: o administrador gerencia pontos pelo Django admin."""

    def setUp(self):
        self.admin = User.objects.create_superuser("admin@exemplo.com", "admin@exemplo.com", "S3nh@-admin-2026")
        self.client.force_login(self.admin)
        self.pet = Material.objects.get(nome="Garrafas PET")

    def dados(self, **extra):
        base = {
            "nome": "Novo Ecoponto", "ativo": "on", "endereco": "Av. Nova, 10", "bairro": "Centro",
            "cep": "78000-000", "latitude": "-15.6", "longitude": "-56.1",
            "horario": "Seg. a sex., 8h às 17h", "telefone": "(65) 0000-0000",
            "materiais": [self.pet.id],
        }
        base.update(extra)
        return base

    def test_cadastrar_ponto_e_ele_aparece_na_busca(self):
        r = self.client.post(reverse("admin:busca_pontocoleta_add"), self.dados())
        self.assertEqual(r.status_code, 302)
        ponto = PontoColeta.objects.get(nome="Novo Ecoponto")
        self.assertEqual(list(ponto.materiais.all()), [self.pet])
        api = self.client.get(reverse("busca:api_pontos"), {"material": self.pet.id}).json()
        self.assertEqual([p["nome"] for p in api["pontos"]], ["Novo Ecoponto"])

    def test_formulario_de_cadastro_tem_os_campos_pedidos(self):
        html = self.client.get(reverse("admin:busca_pontocoleta_add")).content.decode()
        for campo in ["Endereço", "Horário de funcionamento", "Telefone", "Materiais aceitos", "Latitude", "Longitude"]:
            self.assertIn(campo, html)

    def test_coordenadas_invalidas_sao_rejeitadas(self):
        r = self.client.post(reverse("admin:busca_pontocoleta_add"), self.dados(latitude="123"))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(PontoColeta.objects.count(), 0)

    def test_atualizar_ponto_registra_a_data(self):
        ponto = criar_ponto("Antigo", materiais=["Garrafas PET"])
        antes = ponto.atualizado_em
        r = self.client.post(reverse("admin:busca_pontocoleta_change", args=[ponto.id]),
                             self.dados(nome="Antigo", horario="Todos os dias"))
        self.assertEqual(r.status_code, 302)
        ponto.refresh_from_db()
        self.assertEqual(ponto.horario, "Todos os dias")
        self.assertGreater(ponto.atualizado_em, antes)

    def test_remover_exige_confirmacao_e_some_da_busca(self):
        ponto = criar_ponto("Fechou", materiais=["Garrafas PET"])
        url = reverse("admin:busca_pontocoleta_delete", args=[ponto.id])
        self.assertContains(self.client.get(url), "tem certeza")  # página de confirmação do admin
        self.assertTrue(PontoColeta.objects.filter(pk=ponto.pk).exists())
        self.client.post(url, {"post": "yes"})
        self.assertFalse(PontoColeta.objects.filter(pk=ponto.pk).exists())
        self.assertEqual(self.client.get(reverse("busca:api_pontos")).json()["total"], 0)

    def test_desativar_em_lote_esconde_do_mapa(self):
        ponto = criar_ponto("Temporário")
        r = self.client.post(reverse("admin:busca_pontocoleta_changelist"),
                             {"action": "desativar", "_selected_action": [ponto.id]})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self.client.get(reverse("busca:api_pontos")).json()["total"], 0)

    def test_usuario_comum_nao_acessa_o_admin(self):
        comum = User.objects.create_user("comum@exemplo.com", "comum@exemplo.com", "S3nh@-comum-2026")
        self.client.force_login(comum)
        r = self.client.get(reverse("admin:busca_pontocoleta_add"))
        self.assertEqual(r.status_code, 302)
        self.assertIn("/admin/login/", r["Location"])


class ComandoPontosExemploTests(TestCase):
    def test_carrega_remove_e_nao_duplica(self):
        saida = StringIO()
        call_command("carregar_pontos_exemplo", stdout=saida)
        call_command("carregar_pontos_exemplo", stdout=saida)
        self.assertEqual(PontoColeta.objects.count(), 4)
        self.assertTrue(all(p.materiais.exists() for p in PontoColeta.objects.all()))
        call_command("carregar_pontos_exemplo", "--remover", stdout=saida)
        self.assertEqual(PontoColeta.objects.count(), 0)


class CarregarPontosCuiabaTests(TestCase):
    """Comando com os pontos reais de Cuiabá (o Nominatim é simulado: os testes rodam offline)."""

    def _rodar(self, buscar, *args):
        from io import StringIO
        from unittest import mock

        from django.core.management import call_command

        saida = StringIO()
        with mock.patch("busca.management.commands.carregar_pontos_cuiaba._nominatim", buscar):
            call_command("carregar_pontos_cuiaba", *args, stdout=saida, stderr=saida)
        return saida.getvalue()

    @staticmethod
    def _achou_em_cuiaba(**consulta):
        return (-15.60, -56.09)

    def test_salva_todos_com_materiais_validos(self):
        from busca.management.commands.carregar_pontos_cuiaba import PONTOS

        self._rodar(self._achou_em_cuiaba)
        self.assertEqual(PontoColeta.objects.count(), len(PONTOS))
        for dados in PONTOS:
            ponto = PontoColeta.objects.get(nome=dados["nome"])
            self.assertTrue(ponto.materiais.exists(), f"{ponto.nome} ficou sem materiais")
            self.assertTrue(ponto.endereco)

    def test_todo_material_citado_existe_no_banco(self):
        from busca.management.commands.carregar_pontos_cuiaba import PONTOS
        from residuos.models import Categoria, Material

        for dados in PONTOS:
            for categoria, nomes in dados["materiais"].items():
                self.assertTrue(Categoria.objects.filter(nome=categoria).exists(), categoria)
                for nome in nomes or []:
                    self.assertTrue(Material.objects.filter(categoria__nome=categoria, nome=nome).exists(),
                                    f"{categoria}/{nome}")

    def test_nomes_sao_unicos(self):
        from busca.management.commands.carregar_pontos_cuiaba import PONTOS

        nomes = [p["nome"] for p in PONTOS]
        self.assertEqual(len(nomes), len(set(nomes)))

    def test_rodar_duas_vezes_nao_duplica(self):
        self._rodar(self._achou_em_cuiaba)
        total = PontoColeta.objects.count()
        self._rodar(self._achou_em_cuiaba)
        self.assertEqual(PontoColeta.objects.count(), total)

    def test_resultado_fora_de_cuiaba_e_descartado_e_o_ponto_pulado(self):
        saida = self._rodar(lambda **c: (-23.55, -46.63))  # São Paulo
        self.assertEqual(PontoColeta.objects.count(), 0)
        self.assertIn("PULADO", saida)

    def test_usa_a_segunda_consulta_quando_a_primeira_nao_acha(self):
        chamadas = []

        def buscar(**consulta):
            chamadas.append(consulta)
            return None if "q" in consulta else (-15.60, -56.09)

        from busca.management.commands.carregar_pontos_cuiaba import PONTOS, descobrir_coordenadas

        lat, lng, usada = descobrir_coordenadas(PONTOS[0]["consultas"], buscar=buscar)
        self.assertIn("street", usada)
        self.assertEqual(len(chamadas), 2)

    def test_sem_internet_nao_salva_nada_e_avisa(self):
        from busca.geocodificacao import ServicoIndisponivel

        def fora_do_ar(**consulta):
            raise ServicoIndisponivel("sem rede")

        saida = self._rodar(fora_do_ar)
        self.assertEqual(PontoColeta.objects.count(), 0)
        self.assertIn("Nominatim", saida)

    def test_simular_nao_grava(self):
        saida = self._rodar(self._achou_em_cuiaba, "--simular")
        self.assertEqual(PontoColeta.objects.count(), 0)
        self.assertIn("-15.60000", saida)

    def test_remover_apaga_so_os_da_lista(self):
        outro = PontoColeta.objects.create(nome="Meu ponto", endereco="x", latitude=-15.6, longitude=-56.1)
        self._rodar(self._achou_em_cuiaba)
        self._rodar(self._achou_em_cuiaba, "--remover")
        self.assertEqual(list(PontoColeta.objects.all()), [outro])

    def test_pontos_aparecem_na_api_filtrando_por_material(self):
        from residuos.models import Material

        self._rodar(self._achou_em_cuiaba)
        remedio = Material.objects.get(categoria__nome="Remédios vencidos", nome="Gotas")
        dados = self.client.get(reverse("busca:api_pontos"), {"material": remedio.id}).json()
        nomes = [p["nome"] for p in dados["pontos"]]
        self.assertTrue(nomes)
        self.assertTrue(all("Drogasil" in n or "Phloraceae" in n for n in nomes))
