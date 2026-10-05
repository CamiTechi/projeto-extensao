from django.contrib.auth import get_user_model
from django.test import TestCase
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
