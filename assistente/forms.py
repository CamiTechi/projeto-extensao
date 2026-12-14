from django import forms

from residuos.models import Categoria


class MensagemForm(forms.Form):
    texto = forms.CharField(
        max_length=1000,
        widget=forms.TextInput(
            attrs={"placeholder": "Digite sua dúvida ou descreva o material...", "autocomplete": "off"}
        ),
        error_messages={"required": "Digite uma mensagem antes de enviar."},
    )

    def clean_texto(self):
        texto = self.cleaned_data["texto"].strip()
        if not texto:
            raise forms.ValidationError("Digite uma mensagem antes de enviar.")
        return texto


class FotoForm(forms.Form):
    foto = forms.FileField(
        label="Foto do material",
        widget=forms.ClearableFileInput(attrs={"accept": "image/jpeg,image/png,image/webp"}),
        error_messages={"required": "Escolha uma foto para enviar."},
    )


class CorrecaoForm(forms.Form):
    categoria = forms.ModelChoiceField(
        queryset=Categoria.objects.all(),
        empty_label="Escolha a categoria correta",
        error_messages={"required": "Escolha a categoria correta."},
    )
