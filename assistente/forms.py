from django import forms

<<<<<<< HEAD
from residuos.models import Categoria

=======
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b

class MensagemForm(forms.Form):
    texto = forms.CharField(
        max_length=1000,
        widget=forms.TextInput(
<<<<<<< HEAD
            attrs={"placeholder": "Digite sua dúvida ou descreva o material...", "autocomplete": "off"}
=======
            attrs={"placeholder": "Digite sua dúvida sobre descarte...", "autocomplete": "off"}
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
        ),
        error_messages={"required": "Digite uma mensagem antes de enviar."},
    )

    def clean_texto(self):
        texto = self.cleaned_data["texto"].strip()
        if not texto:
            raise forms.ValidationError("Digite uma mensagem antes de enviar.")
        return texto
<<<<<<< HEAD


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
=======
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
