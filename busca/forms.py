import re

from django import forms

from residuos.models import Categoria, Material

<<<<<<< HEAD
from .models import Avaliacao

=======
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b

class BuscaForm(forms.Form):
    """US08 (categoria + material) e US09 (localização atual ou CEP)."""

    categoria = forms.ModelChoiceField(
        queryset=Categoria.objects.all(),
        label="Categoria",
        empty_label="Selecione a categoria",
        error_messages={"required": "Selecione a categoria do resíduo."},
    )
    material = forms.ModelChoiceField(
        queryset=Material.objects.all(),
        label="Material",
        empty_label="Selecione o material",
        error_messages={"required": "Selecione o material do resíduo."},
    )
    cep = forms.CharField(label="CEP", required=False, max_length=9)
    latitude = forms.FloatField(required=False, widget=forms.HiddenInput)
    longitude = forms.FloatField(required=False, widget=forms.HiddenInput)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # O select de material só oferece os materiais da categoria escolhida
        # (seja ela enviada no POST, seja pré-selecionada via initial/GET).
        self.fields["material"].queryset = Material.objects.none()
        categoria_id = self.data.get("categoria") if self.is_bound else self.initial.get("categoria")
        if categoria_id and str(categoria_id).isdigit():
            self.fields["material"].queryset = Material.objects.filter(categoria_id=categoria_id)

    def clean_cep(self):
        cep = self.cleaned_data.get("cep", "")
        if not cep:
            return ""
        digitos = re.sub(r"\D", "", cep)
        if len(digitos) != 8:
            raise forms.ValidationError("Informe um CEP válido com 8 dígitos.")
        return f"{digitos[:5]}-{digitos[5:]}"

    def clean(self):
        dados = super().clean()
        lat, lng = dados.get("latitude"), dados.get("longitude")
        tem_coordenadas = lat is not None and lng is not None
        if not tem_coordenadas and not dados.get("cep") and not self.errors.get("cep"):
            raise forms.ValidationError(
                "Informe sua localização: use a localização atual ou digite o CEP."
            )
        if tem_coordenadas and not (-90 <= lat <= 90 and -180 <= lng <= 180):
            raise forms.ValidationError("Coordenadas de localização inválidas.")
        return dados
<<<<<<< HEAD


class AvaliacaoForm(forms.ModelForm):
    """US25: nota de 1 a 5 e comentário opcional."""

    nota = forms.TypedChoiceField(
        label="Nota",
        choices=[(5, "5 — Ótimo"), (4, "4 — Bom"), (3, "3 — Regular"), (2, "2 — Ruim"), (1, "1 — Péssimo")],
        coerce=int,
        widget=forms.RadioSelect,
        error_messages={"required": "Escolha uma nota de 1 a 5."},
    )

    class Meta:
        model = Avaliacao
        fields = ["nota", "comentario"]
        labels = {"comentario": "Comentário (opcional)"}
        widgets = {
            "comentario": forms.Textarea(
                attrs={"rows": 3, "maxlength": 500, "placeholder": "Conte como foi sua experiência neste ponto."}
            )
        }

    def clean_comentario(self):
        return self.cleaned_data["comentario"].strip()
=======
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
