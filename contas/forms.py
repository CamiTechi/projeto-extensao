from django import forms
from django.contrib.auth import get_user_model, password_validation
from django.contrib.auth.forms import AuthenticationForm

User = get_user_model()


class CadastroForm(forms.Form):
    """US22: cadastro com nome, e-mail e senha."""

    nome = forms.CharField(label="Nome", max_length=150)
    email = forms.EmailField(label="E-mail")
    senha = forms.CharField(label="Senha", widget=forms.PasswordInput)
    confirmar_senha = forms.CharField(label="Confirmar senha", widget=forms.PasswordInput)

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(username__iexact=email).exists():
            raise forms.ValidationError("Já existe uma conta com este e-mail.")
        return email

    def clean(self):
        dados = super().clean()
        senha, confirmar = dados.get("senha"), dados.get("confirmar_senha")
        if senha and confirmar and senha != confirmar:
            self.add_error("confirmar_senha", "As senhas não conferem.")
        elif senha:
            try:
                password_validation.validate_password(senha)
            except forms.ValidationError as erro:
                self.add_error("senha", erro)
        return dados

    def salvar(self):
<<<<<<< HEAD
        from .models import perfil_do

        dados = self.cleaned_data
        usuario = User.objects.create_user(
=======
        dados = self.cleaned_data
        return User.objects.create_user(
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
            username=dados["email"],
            email=dados["email"],
            password=dados["senha"],
            first_name=dados["nome"],
        )
<<<<<<< HEAD
        perfil_do(usuario)
        return usuario
=======
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b


class LoginForm(AuthenticationForm):
    """US23: autenticação com e-mail e senha (o e-mail é o username)."""

    username = forms.CharField(label="E-mail", widget=forms.EmailInput(attrs={"autofocus": True}))
    password = forms.CharField(label="Senha", widget=forms.PasswordInput)

    error_messages = {
        "invalid_login": "E-mail ou senha incorretos.",
        "inactive": "Esta conta está inativa.",
    }

    def clean_username(self):
        return self.cleaned_data["username"].strip().lower()
<<<<<<< HEAD


LIMITE_FOTO_MB = 3


class EditarPerfilForm(forms.Form):
    """US24: nome, e-mail, telefone (opcional) e, no perfil completo, foto, bairro e bio."""

    nome = forms.CharField(label="Nome completo", max_length=150)
    email = forms.EmailField(label="E-mail")
    telefone = forms.CharField(label="Telefone (opcional)", max_length=20, required=False)
    bairro = forms.CharField(label="Bairro (opcional)", max_length=80, required=False)
    bio = forms.CharField(
        label="Sobre você (opcional)",
        max_length=300,
        required=False,
        widget=forms.Textarea(attrs={"rows": 3, "maxlength": 300}),
    )
    foto = forms.ImageField(
        label="Foto de perfil (opcional)",
        required=False,
        widget=forms.FileInput(attrs={"accept": "image/*"}),
        error_messages={"invalid_image": "Envie uma imagem válida (JPG, PNG ou WebP)."},
    )
    remover_foto = forms.BooleanField(label="Remover minha foto atual", required=False)
    perfil_publico = forms.BooleanField(
        label="Deixar meu perfil público (nome, foto, bairro e avaliações visíveis para outras pessoas)",
        required=False,
    )

    def __init__(self, *args, usuario, **kwargs):
        self.usuario = usuario
        super().__init__(*args, **kwargs)

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        existe = User.objects.filter(username__iexact=email).exclude(pk=self.usuario.pk).exists()
        if existe:
            raise forms.ValidationError("Já existe uma conta com este e-mail.")
        return email

    def clean_telefone(self):
        telefone = self.cleaned_data["telefone"].strip()
        digitos = "".join(c for c in telefone if c.isdigit())
        if telefone and not 8 <= len(digitos) <= 13:
            raise forms.ValidationError("Informe um telefone válido, com DDD.")
        return telefone

    def clean_bairro(self):
        return self.cleaned_data["bairro"].strip()

    def clean_bio(self):
        return self.cleaned_data["bio"].strip()

    def clean_foto(self):
        foto = self.cleaned_data.get("foto")
        if foto and foto.size > LIMITE_FOTO_MB * 1024 * 1024:
            raise forms.ValidationError(f"A foto deve ter no máximo {LIMITE_FOTO_MB} MB.")
        return foto

    def salvar(self):
        from .imagens import processar_avatar
        from .models import perfil_do

        dados = self.cleaned_data
        usuario = self.usuario
        usuario.first_name = dados["nome"]
        usuario.email = dados["email"]
        usuario.username = dados["email"]  # o e-mail é o login
        usuario.save()
        perfil = perfil_do(usuario)
        perfil.telefone = dados["telefone"]
        perfil.bairro = dados["bairro"]
        perfil.bio = dados["bio"]
        perfil.perfil_publico = dados["perfil_publico"]
        nova_foto = dados.get("foto")
        if nova_foto:
            perfil.foto.delete(save=False)  # apaga a anterior do disco
            perfil.foto.save(f"{usuario.pk}.jpg", processar_avatar(nova_foto), save=False)
        elif dados["remover_foto"] and perfil.foto:
            perfil.foto.delete(save=False)
        perfil.save()
        return usuario


class ExcluirContaForm(forms.Form):
    """Exclusão da conta: exige a senha para confirmar."""

    senha = forms.CharField(label="Digite sua senha para confirmar", widget=forms.PasswordInput)

    def __init__(self, *args, usuario, **kwargs):
        self.usuario = usuario
        super().__init__(*args, **kwargs)

    def clean_senha(self):
        senha = self.cleaned_data["senha"]
        if not self.usuario.check_password(senha):
            raise forms.ValidationError("Senha incorreta.")
        return senha
=======
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
