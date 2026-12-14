from django.contrib.auth import get_user_model
<<<<<<< HEAD
from django.test import Client, TestCase
=======
from django.test import TestCase
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
from django.urls import reverse

User = get_user_model()


class CadastroTests(TestCase):
    """US22."""

    def setUp(self):
        self.url = reverse("contas:cadastro")
        self.dados = {"nome": "Ana Souza", "email": "Ana@Exemplo.com",
                      "senha": "S3nh@-forte-2026", "confirmar_senha": "S3nh@-forte-2026"}

    def test_cadastro_cria_usuario_e_autentica(self):
        r = self.client.post(self.url, self.dados)
        self.assertRedirects(r, reverse("core:home"))
        usuario = User.objects.get(username="ana@exemplo.com")
        self.assertEqual(usuario.first_name, "Ana Souza")
        self.assertNotEqual(usuario.password, self.dados["senha"])
        self.assertIn("_auth_user_id", self.client.session)

    def test_email_duplicado_e_rejeitado(self):
        User.objects.create_user("ana@exemplo.com", "ana@exemplo.com", "x")
        r = self.client.post(self.url, self.dados)
        self.assertContains(r, "Já existe uma conta com este e-mail.")
        self.assertEqual(User.objects.count(), 1)

    def test_senhas_diferentes(self):
        r = self.client.post(self.url, {**self.dados, "confirmar_senha": "outra"})
        self.assertContains(r, "As senhas não conferem.")
        self.assertEqual(User.objects.count(), 0)

    def test_senha_fraca_e_rejeitada(self):
        r = self.client.post(self.url, {**self.dados, "senha": "123", "confirmar_senha": "123"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(User.objects.count(), 0)


class LoginTests(TestCase):
    """US23."""

    def setUp(self):
        User.objects.create_user("ana@exemplo.com", "ana@exemplo.com", "S3nh@-forte-2026",
                                 first_name="Ana")

    def test_login_com_email_e_senha(self):
        r = self.client.post(reverse("contas:login"),
                             {"username": "Ana@Exemplo.com", "password": "S3nh@-forte-2026"})
        self.assertRedirects(r, reverse("core:home"))
        self.assertIn("_auth_user_id", self.client.session)

    def test_login_invalido(self):
        r = self.client.post(reverse("contas:login"),
                             {"username": "ana@exemplo.com", "password": "errada"})
        self.assertContains(r, "E-mail ou senha incorretos.")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout_encerra_sessao(self):
        self.client.login(username="ana@exemplo.com", password="S3nh@-forte-2026")
        r = self.client.post(reverse("contas:logout"))
        self.assertRedirects(r, reverse("core:home"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_menu_muda_conforme_autenticacao(self):
        self.assertContains(self.client.get(reverse("core:home")), "Entrar")
        self.client.login(username="ana@exemplo.com", password="S3nh@-forte-2026")
        html = self.client.get(reverse("core:home")).content.decode()
        self.assertIn("id=\"botao-menu-usuario\"", html)
        self.assertIn("Sair", html)
        self.assertNotIn(">Entrar<", html)


class PerfilTests(TestCase):
    """Épico 4 — páginas de conta (US23-US26 e wireframes de perfil)."""

    def setUp(self):
        self.usuario = User.objects.create_user(
            "ana@exemplo.com", "ana@exemplo.com", "S3nh@-forte-2026", first_name="Ana Souza"
        )

    def test_paginas_de_perfil_exigem_login(self):
        for nome in ["contas:visao_geral", "contas:editar_perfil",
                     "contas:minhas_avaliacoes", "contas:locais_favoritos"]:
            r = self.client.get(reverse(nome))
            self.assertRedirects(r, f"{reverse('contas:login')}?next={reverse(nome)}")

    def test_visao_geral_mostra_dados_do_usuario_logado(self):
        self.client.login(username="ana@exemplo.com", password="S3nh@-forte-2026")
        html = self.client.get(reverse("contas:visao_geral")).content.decode()
        self.assertIn("Ana Souza", html)
        self.assertIn("ana@exemplo.com", html)

    def test_sidebar_perfil_presente_nas_quatro_paginas(self):
        self.client.login(username="ana@exemplo.com", password="S3nh@-forte-2026")
        for nome in ["contas:visao_geral", "contas:editar_perfil",
                     "contas:minhas_avaliacoes", "contas:locais_favoritos"]:
            html = self.client.get(reverse(nome)).content.decode()
            self.assertIn("Minha conta", html, nome)
<<<<<<< HEAD


class EditarPerfilTests(TestCase):
    """US24: editar dados pessoais."""

    def setUp(self):
        self.usuario = User.objects.create_user(
            "ana@exemplo.com", "ana@exemplo.com", "S3nh@-forte-2026", first_name="Ana Souza"
        )
        self.outro = User.objects.create_user("bia@exemplo.com", "bia@exemplo.com", "S3nh@-forte-2026")
        self.client.force_login(self.usuario)
        self.url = reverse("contas:editar_perfil")

    def test_formulario_vem_preenchido(self):
        html = self.client.get(self.url).content.decode()
        self.assertIn("Ana Souza", html)
        self.assertIn("ana@exemplo.com", html)

    def test_salva_nome_email_e_telefone(self):
        r = self.client.post(self.url, {"nome": "Ana Maria", "email": "Ana.Maria@Exemplo.com", "telefone": "(65) 99999-0000"}, follow=True)
        self.assertContains(r, "Dados atualizados com sucesso")
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.first_name, "Ana Maria")
        self.assertEqual(self.usuario.email, "ana.maria@exemplo.com")
        self.assertEqual(self.usuario.username, "ana.maria@exemplo.com")  # o e-mail é o login
        self.assertEqual(self.usuario.perfil.telefone, "(65) 99999-0000")
        self.assertContains(self.client.get(reverse("contas:visao_geral")), "(65) 99999-0000")

    def test_continua_logada_depois_de_trocar_o_email(self):
        self.client.post(self.url, {"nome": "Ana", "email": "novo@exemplo.com", "telefone": ""})
        self.assertEqual(self.client.get(reverse("contas:visao_geral")).status_code, 200)
        self.assertTrue(Client().login(username="novo@exemplo.com", password="S3nh@-forte-2026"))

    def test_email_de_outra_conta_e_rejeitado(self):
        r = self.client.post(self.url, {"nome": "Ana", "email": "BIA@exemplo.com", "telefone": ""})
        self.assertContains(r, "Já existe uma conta com este e-mail.")
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.email, "ana@exemplo.com")

    def test_mantem_o_proprio_email(self):
        r = self.client.post(self.url, {"nome": "Ana Nova", "email": "ana@exemplo.com", "telefone": ""}, follow=True)
        self.assertContains(r, "Dados atualizados")

    def test_campos_invalidos(self):
        r = self.client.post(self.url, {"nome": "", "email": "nao-e-email", "telefone": "12"})
        self.assertEqual(r.status_code, 200)
        for campo in ("nome", "email", "telefone"):
            self.assertIn(campo, r.context["form"].errors)


class AlterarSenhaTests(TestCase):
    def setUp(self):
        self.usuario = User.objects.create_user("ana@exemplo.com", "ana@exemplo.com", "S3nh@-forte-2026")
        self.client.force_login(self.usuario)
        self.url = reverse("contas:alterar_senha")

    def test_altera_a_senha_e_mantem_a_sessao(self):
        dados = {"old_password": "S3nh@-forte-2026", "new_password1": "Outra-Senha-9876", "new_password2": "Outra-Senha-9876"}
        r = self.client.post(self.url, dados, follow=True)
        self.assertContains(r, "Senha alterada com sucesso")
        self.assertEqual(self.client.get(reverse("contas:visao_geral")).status_code, 200)
        self.assertTrue(Client().login(username="ana@exemplo.com", password="Outra-Senha-9876"))

    def test_senha_atual_errada(self):
        dados = {"old_password": "errada", "new_password1": "Outra-Senha-9876", "new_password2": "Outra-Senha-9876"}
        self.assertEqual(self.client.post(self.url, dados).status_code, 200)
        self.assertTrue(Client().login(username="ana@exemplo.com", password="S3nh@-forte-2026"))

    def test_senha_fraca(self):
        dados = {"old_password": "S3nh@-forte-2026", "new_password1": "123", "new_password2": "123"}
        self.assertTrue(self.client.post(self.url, dados).context["form"].errors)

    def test_exige_login(self):
        self.assertRedirects(Client().get(self.url), f"{reverse('contas:login')}?next={self.url}")


class RecuperarSenhaTests(TestCase):
    """US24: recuperar senha por e-mail."""

    def setUp(self):
        self.usuario = User.objects.create_user("ana@exemplo.com", "ana@exemplo.com", "S3nh@-forte-2026")

    def _link(self, email):
        return next(l for l in email.body.splitlines() if "/contas/recuperar-senha/" in l).strip().replace("http://testserver", "")

    def test_login_tem_link_para_recuperar(self):
        self.assertContains(self.client.get(reverse("contas:login")), reverse("contas:recuperar_senha"))

    def test_fluxo_completo(self):
        from django.core import mail

        r = self.client.post(reverse("contas:recuperar_senha"), {"email": "ana@exemplo.com"})
        self.assertRedirects(r, reverse("contas:recuperar_senha_enviado"))
        self.assertEqual(len(mail.outbox), 1)
        email = mail.outbox[0]
        self.assertEqual(email.to, ["ana@exemplo.com"])
        self.assertIn("redefinição de senha", email.subject)
        r = self.client.get(self._link(email), follow=True)
        self.assertContains(r, "Criar nova senha")
        r = self.client.post(r.redirect_chain[-1][0], {"new_password1": "Nova-Senha-4321", "new_password2": "Nova-Senha-4321"})
        self.assertRedirects(r, reverse("contas:recuperar_senha_concluido"))
        self.assertTrue(Client().login(username="ana@exemplo.com", password="Nova-Senha-4321"))
        self.assertFalse(Client().login(username="ana@exemplo.com", password="S3nh@-forte-2026"))

    def test_link_so_funciona_uma_vez(self):
        from django.core import mail

        self.client.post(reverse("contas:recuperar_senha"), {"email": "ana@exemplo.com"})
        link = self._link(mail.outbox[0])
        r = self.client.get(link, follow=True)
        self.client.post(r.redirect_chain[-1][0], {"new_password1": "Nova-Senha-4321", "new_password2": "Nova-Senha-4321"})
        self.assertContains(Client().get(link, follow=True), "Link inválido")

    def test_email_desconhecido_nao_revela_nada_e_nao_envia(self):
        from django.core import mail

        r = self.client.post(reverse("contas:recuperar_senha"), {"email": "ninguem@exemplo.com"})
        self.assertRedirects(r, reverse("contas:recuperar_senha_enviado"))
        self.assertEqual(len(mail.outbox), 0)

    def test_link_adulterado(self):
        r = self.client.get(reverse("contas:recuperar_senha_confirmar", args=["abc", "token-falso"]), follow=True)
        self.assertContains(r, "Link inválido")


class MinhasAvaliacoesTests(TestCase):
    def setUp(self):
        from busca.models import Avaliacao, PontoColeta

        self.usuario = User.objects.create_user("ana@exemplo.com", "ana@exemplo.com", "S3nh@-forte-2026")
        self.outra = User.objects.create_user("bia@exemplo.com", "bia@exemplo.com", "S3nh@-forte-2026")
        ponto = PontoColeta.objects.create(nome="Ecoponto Verde", endereco="Rua A", latitude=-15.6, longitude=-56.1)
        Avaliacao.objects.create(ponto=ponto, usuario=self.usuario, nota=4, comentario="Bom atendimento")
        Avaliacao.objects.create(ponto=ponto, usuario=self.outra, nota=1, comentario="Comentário da Bia")

    def test_lista_so_as_avaliacoes_do_proprio_usuario(self):
        self.client.force_login(self.usuario)
        html = self.client.get(reverse("contas:minhas_avaliacoes")).content.decode()
        self.assertIn("Ecoponto Verde", html)
        self.assertIn("Bom atendimento", html)
        self.assertIn("Nota 4/5", html)
        self.assertNotIn("Comentário da Bia", html)

    def test_sem_avaliacoes_convida_a_avaliar(self):
        novo = User.objects.create_user("c@exemplo.com", "c@exemplo.com", "S3nh@-forte-2026")
        self.client.force_login(novo)
        self.assertContains(self.client.get(reverse("contas:minhas_avaliacoes")), "ainda não avaliou")


# ---------------------------------------------------------------------------
# Perfil completo, favoritos, perfil público e exclusão de conta
# ---------------------------------------------------------------------------
import shutil
import tempfile
from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from PIL import Image

from busca.models import Avaliacao, PontoColeta
from contas.models import Favorito, perfil_do

SENHA = "S3nh@-forte-2026"


def _imagem(formato="PNG", tamanho=(600, 300), nome="foto.png", modo="RGB"):
    buffer = BytesIO()
    Image.new(modo, tamanho, (30, 120, 60)).save(buffer, format=formato)
    tipo = {"PNG": "image/png", "JPEG": "image/jpeg"}[formato]
    return SimpleUploadedFile(nome, buffer.getvalue(), content_type=tipo)


class MediaTemporariaMixin:
    """Grava as fotos de teste numa pasta temporária, apagada no fim."""

    @classmethod
    def setUpClass(cls):
        cls._media = tempfile.mkdtemp()
        cls._override = override_settings(MEDIA_ROOT=cls._media)
        cls._override.enable()
        super().setUpClass()

    def tearDown(self):
        shutil.rmtree(self._media + "/avatares", ignore_errors=True)  # cada teste começa sem fotos
        super().tearDown()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._override.disable()
        shutil.rmtree(cls._media, ignore_errors=True)


class PerfilCompletoTests(MediaTemporariaMixin, TestCase):
    def setUp(self):
        self.usuario = User.objects.create_user("ana@exemplo.com", "ana@exemplo.com", SENHA, first_name="Ana Souza")
        self.client.force_login(self.usuario)
        self.url = reverse("contas:editar_perfil")
        self.base = {"nome": "Ana Souza", "email": "ana@exemplo.com", "telefone": ""}

    def test_salva_bairro_bio_e_privacidade(self):
        dados = {**self.base, "bairro": "Goiabeiras", "bio": "Separo o lixo desde 2020.", "perfil_publico": "on"}
        self.client.post(self.url, dados)
        perfil = perfil_do(self.usuario)
        self.assertEqual(perfil.bairro, "Goiabeiras")
        self.assertEqual(perfil.bio, "Separo o lixo desde 2020.")
        self.assertTrue(perfil.perfil_publico)

    def test_perfil_comeca_privado_e_desmarcar_torna_privado(self):
        self.assertFalse(perfil_do(self.usuario).perfil_publico)
        self.client.post(self.url, {**self.base, "perfil_publico": "on"})
        self.assertTrue(perfil_do(self.usuario).perfil_publico)
        self.client.post(self.url, self.base)
        self.assertFalse(perfil_do(self.usuario).perfil_publico)

    def test_foto_vira_jpeg_quadrado_256(self):
        r = self.client.post(self.url, {**self.base, "foto": _imagem()})
        self.assertRedirects(r, self.url)
        foto = perfil_do(self.usuario).foto
        with Image.open(foto.path) as imagem:
            self.assertEqual(imagem.format, "JPEG")
            self.assertEqual(imagem.size, (256, 256))

    def test_png_com_transparencia_e_aceito(self):
        r = self.client.post(self.url, {**self.base, "foto": _imagem(modo="RGBA", nome="t.png")})
        self.assertRedirects(r, self.url)
        self.assertTrue(perfil_do(self.usuario).foto)

    def test_arquivo_que_nao_e_imagem_e_recusado(self):
        falso = SimpleUploadedFile("virus.png", b"isto nao e uma imagem", content_type="image/png")
        r = self.client.post(self.url, {**self.base, "foto": falso})
        self.assertContains(r, "Envie uma imagem válida")
        self.assertFalse(perfil_do(self.usuario).foto)

    def test_foto_grande_demais_e_recusada(self):
        grande = SimpleUploadedFile("g.png", _imagem().read() + b"0" * (3 * 1024 * 1024), content_type="image/png")
        r = self.client.post(self.url, {**self.base, "foto": grande})
        self.assertContains(r, "no máximo 3 MB")

    def test_trocar_foto_nao_deixa_arquivo_orfao(self):
        import os

        self.client.post(self.url, {**self.base, "foto": _imagem()})
        self.client.post(self.url, {**self.base, "foto": _imagem(formato="JPEG", nome="b.jpg")})
        pasta = os.path.dirname(perfil_do(self.usuario).foto.path)
        self.assertEqual(len(os.listdir(pasta)), 1)

    def test_remover_foto(self):
        self.client.post(self.url, {**self.base, "foto": _imagem()})
        caminho = perfil_do(self.usuario).foto.path
        self.client.post(self.url, {**self.base, "remover_foto": "on"})
        import os

        self.assertFalse(perfil_do(self.usuario).foto)
        self.assertFalse(os.path.exists(caminho))

    def test_sem_foto_o_menu_mostra_iniciais(self):
        html = self.client.get(reverse("core:home")).content.decode()
        self.assertIn("avatar-iniciais", html)
        self.assertIn(">AS<", html)

    def test_cadastro_cria_o_perfil(self):
        Client().post(reverse("contas:cadastro"), {"nome": "Bia", "email": "bia@exemplo.com",
                                                   "senha": SENHA, "confirmar_senha": SENHA})
        self.assertTrue(User.objects.get(username="bia@exemplo.com").perfil)


class FavoritosTests(TestCase):
    def setUp(self):
        self.ana = User.objects.create_user("ana@exemplo.com", "ana@exemplo.com", SENHA, first_name="Ana")
        self.bia = User.objects.create_user("bia@exemplo.com", "bia@exemplo.com", SENHA, first_name="Bia")
        self.p1 = PontoColeta.objects.create(nome="Beta Ecoponto", endereco="Rua A", latitude=-15.6, longitude=-56.1)
        self.p2 = PontoColeta.objects.create(nome="Alfa Ecoponto", endereco="Rua B", latitude=-15.61, longitude=-56.11)
        self.inativo = PontoColeta.objects.create(nome="Fechado", endereco="Rua C", latitude=-15.6,
                                                  longitude=-56.1, ativo=False)
        self.client.force_login(self.ana)

    def _alternar(self, ponto, **extra):
        return self.client.post(reverse("contas:alternar_favorito", args=[ponto.id]), **extra)

    def test_favoritar_e_desfavoritar(self):
        self._alternar(self.p1)
        self.assertTrue(Favorito.objects.filter(usuario=self.ana, ponto=self.p1).exists())
        self._alternar(self.p1)
        self.assertFalse(Favorito.objects.filter(usuario=self.ana, ponto=self.p1).exists())

    def test_alternar_exige_login_e_post(self):
        url = reverse("contas:alternar_favorito", args=[self.p1.id])
        self.assertEqual(self.client.get(url).status_code, 405)
        r = Client().post(url)
        self.assertRedirects(r, f"{reverse('contas:login')}?next={url}")
        self.assertEqual(Favorito.objects.count(), 0)

    def test_ponto_inativo_ou_inexistente_da_404(self):
        self.assertEqual(self._alternar(self.inativo).status_code, 404)
        self.assertEqual(self.client.post(reverse("contas:alternar_favorito", args=[9999])).status_code, 404)

    def test_resposta_json_para_o_mapa(self):
        r = self._alternar(self.p1, headers={"X-Requested-With": "fetch"})
        self.assertEqual(r.json(), {"favorito": True})
        r = self._alternar(self.p1, headers={"X-Requested-With": "fetch"})
        self.assertEqual(r.json(), {"favorito": False})

    def test_redirect_externo_e_ignorado(self):
        r = self.client.post(reverse("contas:alternar_favorito", args=[self.p1.id]),
                             {"next": "https://site-malicioso.example/"})
        self.assertRedirects(r, reverse("busca:detalhe", args=[self.p1.id]))

    def test_cada_pessoa_ve_so_os_seus(self):
        Favorito.objects.create(usuario=self.bia, ponto=self.p1)
        Favorito.objects.create(usuario=self.ana, ponto=self.p2)
        html = self.client.get(reverse("contas:locais_favoritos")).content.decode()
        self.assertIn("Alfa Ecoponto", html)
        self.assertNotIn("Beta Ecoponto", html)

    def test_pontos_desativados_somem_da_lista(self):
        Favorito.objects.create(usuario=self.ana, ponto=self.inativo)
        self.assertNotContains(self.client.get(reverse("contas:locais_favoritos")), "Fechado")

    def test_lista_vazia_convida_a_favoritar(self):
        self.assertContains(self.client.get(reverse("contas:locais_favoritos")), "ainda não salvou")

    def test_ordenacao(self):
        Favorito.objects.create(usuario=self.ana, ponto=self.p1)
        Favorito.objects.create(usuario=self.ana, ponto=self.p2)
        Avaliacao.objects.create(ponto=self.p1, usuario=self.bia, nota=5)
        Avaliacao.objects.create(ponto=self.p2, usuario=self.bia, nota=2)

        def nomes(ordem):
            r = self.client.get(reverse("contas:locais_favoritos"), {"ordem": ordem})
            return [i["ponto"].nome for i in r.context["itens"]]

        self.assertEqual(nomes("recentes"), ["Alfa Ecoponto", "Beta Ecoponto"])
        self.assertEqual(nomes("nome"), ["Alfa Ecoponto", "Beta Ecoponto"])
        self.assertEqual(nomes("nota"), ["Beta Ecoponto", "Alfa Ecoponto"])
        self.assertEqual(nomes("invalida"), ["Alfa Ecoponto", "Beta Ecoponto"])

    def test_remover_pela_lista_volta_para_a_lista(self):
        Favorito.objects.create(usuario=self.ana, ponto=self.p1)
        r = self.client.post(reverse("contas:alternar_favorito", args=[self.p1.id]),
                             {"next": reverse("contas:locais_favoritos")})
        self.assertRedirects(r, reverse("contas:locais_favoritos"))
        self.assertEqual(Favorito.objects.count(), 0)

    def test_detalhe_mostra_estado_do_favorito(self):
        url = reverse("busca:detalhe", args=[self.p1.id])
        self.assertContains(self.client.get(url), "Favoritar")
        Favorito.objects.create(usuario=self.ana, ponto=self.p1)
        self.assertContains(self.client.get(url), "Nos favoritos")
        self.assertContains(Client().get(url), "Entre para favoritar")

    def test_api_informa_favoritos_e_login(self):
        Favorito.objects.create(usuario=self.ana, ponto=self.p1)
        dados = self.client.get(reverse("busca:api_pontos")).json()
        por_nome = {p["nome"]: p for p in dados["pontos"]}
        self.assertTrue(dados["logado"])
        self.assertTrue(por_nome["Beta Ecoponto"]["favorito"])
        self.assertFalse(por_nome["Alfa Ecoponto"]["favorito"])
        anonimo = Client().get(reverse("busca:api_pontos")).json()
        self.assertFalse(anonimo["logado"])
        self.assertFalse(any(p["favorito"] for p in anonimo["pontos"]))


class PerfilPublicoTests(TestCase):
    def setUp(self):
        self.ana = User.objects.create_user("ana@exemplo.com", "ana@exemplo.com", SENHA, first_name="Ana Souza")
        self.bia = User.objects.create_user("bia@exemplo.com", "bia@exemplo.com", SENHA, first_name="Bia")
        self.ponto = PontoColeta.objects.create(nome="Ecoponto Verde", endereco="Rua A", latitude=-15.6, longitude=-56.1)
        Avaliacao.objects.create(ponto=self.ponto, usuario=self.ana, nota=4, comentario="Atendimento rápido")
        perfil = perfil_do(self.ana)
        perfil.bairro, perfil.bio, perfil.telefone = "Goiabeiras", "Recicladora", "(65) 99999-0000"
        perfil.perfil_publico = True
        perfil.save()
        self.url = reverse("contas:perfil_publico", args=[self.ana.pk])

    def test_visitante_ve_perfil_publico_sem_dados_privados(self):
        html = Client().get(self.url).content.decode()
        for esperado in ("Ana Souza", "Goiabeiras", "Recicladora", "Ecoponto Verde", "Atendimento rápido"):
            self.assertIn(esperado, html)
        self.assertNotIn("ana@exemplo.com", html)
        self.assertNotIn("99999-0000", html)

    def test_perfil_privado_da_404_para_outros(self):
        perfil = perfil_do(self.ana)
        perfil.perfil_publico = False
        perfil.save()
        self.assertEqual(Client().get(self.url).status_code, 404)
        self.client.force_login(self.bia)
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_dona_ve_o_proprio_perfil_privado(self):
        perfil = perfil_do(self.ana)
        perfil.perfil_publico = False
        perfil.save()
        self.client.force_login(self.ana)
        self.assertContains(self.client.get(self.url), "Seu perfil está privado")

    def test_usuario_inexistente_ou_inativo(self):
        self.assertEqual(Client().get(reverse("contas:perfil_publico", args=[9999])).status_code, 404)
        self.bia.is_active = False
        self.bia.save()
        self.assertEqual(Client().get(reverse("contas:perfil_publico", args=[self.bia.pk])).status_code, 404)

    def test_ponto_desativado_nao_aparece_no_perfil(self):
        self.ponto.ativo = False
        self.ponto.save()
        self.assertNotContains(Client().get(self.url), "Ecoponto Verde")

    def test_comunidade_no_detalhe_respeita_a_privacidade(self):
        Avaliacao.objects.create(ponto=self.ponto, usuario=self.bia, nota=2, comentario="Fechado quando fui")
        html = Client().get(reverse("busca:detalhe", args=[self.ponto.id])).content.decode()
        self.assertIn(self.url, html)            # Ana é pública: nome com link
        self.assertIn("Anônimo", html)           # Bia é privada
        self.assertNotIn(reverse("contas:perfil_publico", args=[self.bia.pk]), html)
        self.assertIn("Fechado quando fui", html)  # o comentário aparece mesmo anônimo
        self.assertIn("3.0", html.replace(",", "."))  # média (4+2)/2


class ExcluirContaTests(MediaTemporariaMixin, TestCase):
    def setUp(self):
        self.ana = User.objects.create_user("ana@exemplo.com", "ana@exemplo.com", SENHA, first_name="Ana")
        self.ponto = PontoColeta.objects.create(nome="Ecoponto", endereco="Rua A", latitude=-15.6, longitude=-56.1)
        Avaliacao.objects.create(ponto=self.ponto, usuario=self.ana, nota=5)
        Favorito.objects.create(usuario=self.ana, ponto=self.ponto)
        self.client.force_login(self.ana)
        self.url = reverse("contas:excluir_conta")

    def test_exige_login(self):
        self.assertRedirects(Client().get(self.url), f"{reverse('contas:login')}?next={self.url}")

    def test_senha_errada_nao_exclui(self):
        r = self.client.post(self.url, {"senha": "errada"})
        self.assertContains(r, "Senha incorreta.")
        self.assertTrue(User.objects.filter(pk=self.ana.pk).exists())

    def test_exclui_conta_avaliacoes_favoritos_e_foto(self):
        self.client.post(reverse("contas:editar_perfil"),
                         {"nome": "Ana", "email": "ana@exemplo.com", "telefone": "", "foto": _imagem()})
        import os

        caminho = perfil_do(self.ana).foto.path
        self.assertTrue(os.path.exists(caminho))
        r = self.client.post(self.url, {"senha": SENHA}, follow=True)
        self.assertContains(r, "Sua conta foi excluída")
        self.assertFalse(User.objects.exists())
        self.assertEqual(Avaliacao.objects.count(), 0)
        self.assertEqual(Favorito.objects.count(), 0)
        self.assertFalse(os.path.exists(caminho))
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertEqual(PontoColeta.objects.count(), 1)  # o ponto continua
=======
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
