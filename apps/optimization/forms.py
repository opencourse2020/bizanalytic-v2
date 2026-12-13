import json

from django import forms
from django.core.signing import Signer

from apps.analytics.evidence import identity

from .inputs import Invalid, Size, cases, limits


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError
    return obj


class ScenarioForm(forms.Form):
    configuration = forms.CharField(max_length=200000, widget=forms.Textarea)
    revision = forms.CharField(required=False, widget=forms.HiddenInput)
    confirm = forms.BooleanField(
        required=False,
        label="I confirm the scope, rates, eligibility, service definitions, assumptions and all inapplicable constraints",
    )

    def __init__(self, *args, analysis, **kwargs):
        super().__init__(*args, **kwargs)
        self.analysis = analysis

    def clean_configuration(self):
        try:
            data = json.loads(self.cleaned_data["configuration"], object_pairs_hook=unique)
            cases(data, self.analysis.context["options"]["currency"], limits())
        except Size as exc:
            raise forms.ValidationError(str(exc), code="unsupported_size") from exc
        except Invalid as exc:
            raise forms.ValidationError(str(exc), code="invalid_inputs") from exc
        except (ValueError, RecursionError, TypeError) as exc:
            raise forms.ValidationError("Use valid JSON with unique keys.") from exc
        return data

    def digest(self):
        return Signer(salt="optimization.review").sign(
            identity(
                [self.analysis.pk, self.analysis.signature, self.cleaned_data["configuration"]]
            )
        )
