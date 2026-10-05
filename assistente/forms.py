from django import forms


class MensagemForm(forms.Form):
    texto = forms.CharField(
        max_length=1000,
        widget=forms.TextInput(
            attrs={"placeholder": "Digite sua dúvida sobre descarte...", "autocomplete": "off"}
        ),
        error_messages={"required": "Digite uma mensagem antes de enviar."},
    )

    def clean_texto(self):
        texto = self.cleaned_data["texto"].strip()
        if not texto:
            raise forms.ValidationError("Digite uma mensagem antes de enviar.")
        return texto
