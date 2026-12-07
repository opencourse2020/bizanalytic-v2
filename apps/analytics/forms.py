from django import forms


class RunForm(forms.Form):
    confirm = forms.BooleanField(
        label="Analyze this finalized version or reuse its existing evidence"
    )
