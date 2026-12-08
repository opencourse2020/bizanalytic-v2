from django import forms

from .models import Review
from .registry import LIMITS


class GenerateForm(forms.Form):
    executions = forms.ModelMultipleChoiceField(queryset=None, required=False)
    terms = forms.BooleanField(
        required=False,
        label="I confirm equivalent charge and service terms within each exact peer group across the selected history",
    )
    service = forms.IntegerField(
        required=False,
        min_value=0,
        max_value=10000,
        label="Optional minimum on-time rate in basis points",
    )
    dependency = forms.IntegerField(
        required=False,
        min_value=0,
        max_value=10000,
        label="Optional maximum identified carrier shipment share in basis points",
    )

    def __init__(self, *args, executions, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["executions"].queryset = executions

    def clean_executions(self):
        jobs = self.cleaned_data["executions"]
        if len(jobs) > LIMITS["executions"]:
            raise forms.ValidationError("Select at most four executions.")
        return [job.pk for job in jobs]


class ReviewForm(forms.Form):
    status = forms.ChoiceField(choices=Review.Status.choices)
