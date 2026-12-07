from django import forms

from .mapping import DEFAULTS, OPTIONS, validate_snapshot
from .schema import ALIASES, COMPONENTS, REQUIRED

LABELS = {
    "inclusive": "Reported charge is all-in",
    "unknown": "Unknown",
    "excludes": "Reported charge excludes specified components",
    "components": "Separate components only",
    "iso": "ISO (YYYY-MM-DD)",
    "mdy": "Month before day",
    "dmy": "Day before month",
    "dot": "Dot decimal, comma grouping",
    "comma": "Comma decimal, dot grouping",
    "none": "No comparable pair",
    "calendar_date": "Comparable local calendar dates",
    "timestamp": "Comparable ISO timestamps with explicit offsets",
    "duration": "Durations in hours from the same starting event",
}


def label(value):
    return LABELS.get(value, value.replace("_", " ").capitalize() or "Not declared")


class UploadForm(forms.Form):
    name = forms.CharField(max_length=120, label="Dataset name")
    source = forms.FileField(label="CSV or XLSX file")


class ReplacementForm(forms.Form):
    source = forms.FileField(label="CSV or XLSX file")


class WorksheetForm(forms.Form):
    worksheet = forms.ChoiceField()

    def __init__(self, *args, worksheets, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["worksheet"].choices = [(value, value) for value in worksheets]


class MappingForm(forms.Form):
    revision = forms.CharField(max_length=32, widget=forms.HiddenInput)
    source_label = forms.CharField(max_length=120, label="Source or export label")
    period_start = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))
    period_end = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))
    shipper_confirmed = forms.BooleanField(
        label="I confirm this source represents one row per shipment and shipper-paid freight.",
    )
    components_disjoint = forms.BooleanField(
        required=False,
        label="Mapped surcharge and accessorial buckets are distinct charges.",
    )
    excluded_components = forms.MultipleChoiceField(
        required=False,
        choices=[(x, label(x)) for x in COMPONENTS],
        widget=forms.CheckboxSelectMultiple,
    )

    def __init__(self, *args, version, **kwargs):
        self.header_count = len(version.inspection["headers"])
        self.column_names = version.inspection["headers"]
        prior = version.mapping
        defaults = {**DEFAULTS, **prior.get("options", {})}
        hinted = prior.get("columns", version.inspection["suggestions"]["columns"])
        defaults.update({f"column_{key}": val for key, val in hinted.items()})
        # Explicitly reconfirm this attestation even when editing a prior snapshot.
        defaults["shipper_confirmed"] = False
        defaults["revision"] = version.inspection["revision"]
        super().__init__(*args, initial=defaults, **kwargs)
        for key, values in OPTIONS.items():
            choices = [(x, label(x)) for x in values]
            if key == "currency":
                choices.insert(0, ("", "Confirm dataset currency"))
            elif key == "charge_basis":
                choices.insert(0, ("", "Confirm charge basis"))
            self.fields[key] = forms.ChoiceField(choices=choices, required="" not in values)
        if not prior:
            self.initial["charge_basis"] = ""
        column_choices = [
            ("", "Unmapped"),
            *[(str(i), value) for i, value in enumerate(self.column_names)],
        ]
        for name in ALIASES:
            ambiguous = version.inspection["suggestions"]["ambiguous"].get(name, [])
            self.fields[f"column_{name}"] = forms.ChoiceField(
                label=label(name),
                choices=column_choices,
                required=(name in REQUIRED),
                help_text="More than one interpretation is possible. Confirm the actual source meaning."
                if ambiguous
                else "",
            )

    def clean(self):
        data = super().clean()
        if self.errors:
            return data
        columns = {
            name: int(data[f"column_{name}"]) for name in ALIASES if data[f"column_{name}"] != ""
        }
        keys = (
            *OPTIONS,
            "shipper_confirmed",
            "components_disjoint",
            "excluded_components",
            "source_label",
        )
        options = {key: data[key] for key in keys}
        for key in ("period_start", "period_end"):
            options[key] = data[key].isoformat()
        for error in validate_snapshot(columns, options, self.header_count):
            self.add_error(None, error)
        data.update(columns=columns, options=options)
        return data


class FinalizeForm(forms.Form):
    review_token = forms.UUIDField(widget=forms.HiddenInput)
    accept_exclusions = forms.BooleanField(
        required=False,
        label="I accept the listed row exclusions and the resulting reduction in coverage.",
    )
