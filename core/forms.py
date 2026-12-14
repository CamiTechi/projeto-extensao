from django import forms


class ContatoForm(forms.Form):
    nome = forms.CharField(label="Nome", max_length=150)
    email = forms.EmailField(label="E-mail")
    assunto = forms.CharField(label="Assunto", max_length=150)
    mensagem = forms.CharField(label="Mensagem", widget=forms.Textarea, max_length=2000)
