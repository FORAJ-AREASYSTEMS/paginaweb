from django import forms
from django.core.exceptions import ValidationError

from .models import DebatePost, DebateReport
from .news import NEWS_TOPICS


class NewsFilterForm(forms.Form):
    topic = forms.ChoiceField(
        label="Temática",
        choices=tuple((slug, item["label"]) for slug, item in NEWS_TOPICS.items()),
        required=False,
    )
    region = forms.ChoiceField(label="Región", required=False)
    country = forms.ChoiceField(label="País", required=False)

    def __init__(self, *args, countries, regions, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["region"].choices = (("", "Todas las regiones"),) + tuple(regions)
        self.fields["country"].choices = (("", "Todos los países"),) + tuple(
            (country["code"], country["name_es"]) for country in countries
        )


class CountryFilterForm(forms.Form):
    q = forms.CharField(
        label="Buscar país",
        required=False,
        max_length=80,
        strip=True,
    )
    region = forms.ChoiceField(label="Región", required=False)

    def __init__(self, *args, regions, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["region"].choices = (("", "Todas las regiones"),) + tuple(regions)


class DebatePostForm(forms.ModelForm):
    website = forms.CharField(
        required=False,
        label="",
        widget=forms.HiddenInput,
    )

    class Meta:
        model = DebatePost
        fields = ("author_alias", "body")
        labels = {
            "author_alias": "Nombre o seudónimo",
            "body": "Tu aporte",
        }
        widgets = {
            "author_alias": forms.TextInput(attrs={"maxlength": 40}),
            "body": forms.Textarea(attrs={"rows": 5, "maxlength": 2_000}),
        }

    def clean_website(self):
        if self.cleaned_data["website"]:
            raise ValidationError("No se pudo validar el envío. Recargá e intentá nuevamente.")
        return ""


class DebateReportForm(forms.ModelForm):
    reason = forms.ChoiceField(
        choices=[("", "Seleccioná un motivo"), *DebateReport.Reason.choices],
        label="Motivo del reporte",
    )

    class Meta:
        model = DebateReport
        fields = ("reason",)
