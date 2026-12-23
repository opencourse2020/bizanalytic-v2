from django import forms
from django.conf import settings

# Provisional qualification inputs, configurable without changing historical leads.
FREIGHT_SPEND = (
    ("under_250k", "Under USD 250,000"),
    ("250k_1m", "USD 250,000 to under 1 million"),
    ("1m_5m", "USD 1 million to under 5 million"),
    ("5m_plus", "USD 5 million or more"),
)
ORDER_VOLUME = (
    ("under_1k", "Under 1,000"),
    ("1k_10k", "1,000 to under 10,000"),
    ("10k_50k", "10,000 to under 50,000"),
    ("50k_plus", "50,000 or more"),
)
MODES = (
    ("ltl", "Less than truckload"),
    ("ftl", "Full truckload"),
    ("intermodal", "Intermodal"),
    ("other", "Other"),
)


class InquiryForm(forms.Form):
    submission = forms.CharField(widget=forms.HiddenInput, max_length=256)
    name = forms.CharField(max_length=120)
    email = forms.EmailField(max_length=254)
    company = forms.CharField(max_length=160, required=False)
    details = forms.CharField(
        max_length=3000,
        widget=forms.Textarea,
        required=False,
        help_text="Describe your question. Omit private shipment records, payment details and documents.",
    )
    report = forms.IntegerField(required=False, min_value=1, max_value=2**63 - 1, label="Report ID")
    share_report = forms.BooleanField(
        required=False,
        label="I allow authorized advisory staff to see this report's identifier, type and creation date.",
    )

    def __init__(self, *args, workspace=None, **kwargs):
        super().__init__(*args, **kwargs)
        if self.is_bound and self.data.get("share_report") in ("0", "false", "False"):
            self.data = self.data.copy()
            self.data["share_report"] = ""
        if not workspace:
            del self.fields["report"]
            del self.fields["share_report"]
        elif self.is_bound and not self.fields["share_report"].widget.value_from_datadict(
            self.data, self.files, "share_report"
        ):
            self.data = self.data.copy()
            self.data["report"] = ""
        required = getattr(settings, "ADVISORY_REQUIRED_FIELDS", ("name", "email"))
        for field in ("name", "email", "company", "details", *self.inputs):
            self.fields[field].required = field in required

    def clean(self):
        data = super().clean()
        if self.files:
            raise forms.ValidationError("Submit the inquiry without attachments.")
        if any(len(values) > 1 for key, values in self.data.lists() if key != "modes"):
            raise forms.ValidationError("Submit one value per field.")
        if self.data.get("share_report") not in (None, "", "on", "true", "True", "1"):
            raise forms.ValidationError("Use the consent checkbox to share report context.")
        if self.data.get("share_report") and "share_report" not in self.fields:
            raise forms.ValidationError("Sign in to an eligible workspace before sharing a report.")
        if data.get("share_report") and not data.get("report"):
            self.add_error("report", "Choose the exact report you want to share.")
        return data


class FreightForm(InquiryForm):
    inputs = ("modes", "annual_spend")
    modes = forms.MultipleChoiceField(
        required=False,
        choices=MODES,
        widget=forms.CheckboxSelectMultiple,
        label="Transportation modes",
    )
    annual_spend = forms.ChoiceField(required=False, label="Annual freight spend")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["annual_spend"].choices = [
            ("", "Prefer not to say"),
            *getattr(settings, "ADVISORY_FREIGHT_SPEND_BANDS", FREIGHT_SPEND),
        ]


class EcommerceForm(InquiryForm):
    inputs = ("monthly_orders", "carriers")
    monthly_orders = forms.ChoiceField(required=False, label="Monthly order volume")
    carriers = forms.CharField(required=False, max_length=200, label="Carriers used")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["monthly_orders"].choices = [
            ("", "Prefer not to say"),
            *getattr(settings, "ADVISORY_MONTHLY_ORDER_BANDS", ORDER_VOLUME),
        ]
