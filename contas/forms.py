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
        dados = self.cleaned_data
        return User.objects.create_user(
            username=dados["email"],
            email=dados["email"],
            password=dados["senha"],
            first_name=dados["nome"],
        )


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
