"""P7C: production ingestion journey on the real P5A routes (frontend templates only).

Every request goes through the actual ingestion URLs with Django's test client: native form
posts, real CSRF middleware where it matters, no preview routes and no header rewriting.
"""

import re
from collections import Counter
from html.parser import HTMLParser
from uuid import uuid4

import pytest
from django.db import connection
from django.template.loader import render_to_string
from django.test import Client
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from apps.ingestion import services
from apps.ingestion.capabilities import DEFINITIONS
from apps.ingestion.forms import MappingForm
from apps.ingestion.models import DatasetVersion
from apps.ingestion.schema import ALIASES

from .p5a_fixtures import EXCEPTIONS, FREIGHT, MINIMAL, workbook
from .test_p5a_workflow import customer, file, mapping_body, route, submit

pytestmark = pytest.mark.django_db
State = DatasetVersion.State
SLASH_DATES = (
    b"ShipmentID,Date_ship,OriginCity,DestinationCity,Charge\n"
    b"SLASH-1,07/03/2026,Synthetic North,Synthetic South,100.00\n"
    b"SLASH-2,07/04/2026,Synthetic South,Synthetic North,120.00\n"
)
HOSTILE = (
    b"ShipmentID,<b>Ship</b>,OriginCity,DestinationCity\n"
    b'H-1,2026-09-10,<img src=x onerror="alert(1)">,Synthetic South\n'
)


@pytest.fixture(autouse=True)
def private_storage(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path / "workspace-private"


@pytest.fixture
def account(client):
    user, workspace = customer("p7c-buyer")
    client.force_login(user)
    return user, workspace


class Forms(HTMLParser):
    """Collect, per <form>, its action and every named control (name -> occurrences)."""

    def __init__(self):
        super().__init__()
        self.forms = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "form":
            self.forms.append({"action": attrs.get("action"), "names": Counter(), "attrs": {}})
        elif tag in ("input", "select", "textarea") and self.forms and attrs.get("name"):
            self.forms[-1]["names"][attrs["name"]] += 1
            self.forms[-1]["attrs"].setdefault(attrs["name"], []).append(attrs)


def forms(html):
    parser = Forms()
    parser.feed(html)
    return parser.forms


def form_for(html, action):
    matches = [f for f in forms(html) if f["action"] == action]
    assert len(matches) == 1, f"expected one form posting to {action}"
    return matches[0]


def page(client, url):
    response = client.get(url)
    assert response.status_code == 200
    return response.content.decode()


def section(html, start, end):
    return html[html.index(start) : html.index(end, html.index(start))]


# ---------------------------------------------------------------- upload and replacement


def test_upload_page_is_a_native_multipart_form_without_hardcoded_limits(client, account):
    _, workspace = account
    html = page(client, route("upload", workspace))
    form = form_for(html, None)
    assert set(form["names"]) == {"csrfmiddlewaretoken", "name", "source"}
    assert 'enctype="multipart/form-data"' in html and 'method="post"' in html
    source = form["attrs"]["source"][0]
    assert source["type"] == "file" and source["accept"] == ".csv,.xlsx" and "required" in source
    assert form["attrs"]["name"][0]["maxlength"] == "120"
    assert 'aria-current="step"' in html and "Upload and inspect" in html
    for limit in ("5 MB", "5 MiB", "20,000", "20000", "80 columns", "12 worksheets"):
        assert limit not in html
    assert "Upload limits for file size, rows, columns and worksheets apply" in html
    assert "stored privately for this workspace" in html
    assert f'href="{route("history", workspace)}">Cancel' in html
    assert "data-bz-submit-once" in html and "data-bz-upload" in html


def test_replacement_page_has_no_name_and_promises_no_retroactive_change(client, account):
    user, workspace = account
    version = services.upload(user, workspace.pk, file(), "Existing")
    url = reverse("ingestion:replace", args=[workspace.pk, version.dataset_id])
    html = page(client, url)
    assert set(form_for(html, None)["names"]) == {"csrfmiddlewaretoken", "source"}
    assert "Upload a new version" in html and "Existing versions stay as they are" in html
    dataset_url = reverse("ingestion:dataset", args=[workspace.pk, version.dataset_id])
    assert f'href="{dataset_url}">Cancel' in html


def test_upload_errors_are_summarised_bound_and_recoverable(client, account):
    _, workspace = account
    response = client.post(
        route("upload", workspace), {"name": "Kept name", "source": file(MINIMAL, "freight.xlsm")}
    )
    assert response.status_code == 400
    html = response.content.decode()
    assert 'role="alert"' in html and "data-bz-error-summary" in html
    assert "The file couldn't be used" in html
    assert "Upload a CSV or a standard XLSX file." in html
    assert 'value="Kept name"' in html and 'aria-invalid="true"' in html
    assert "Choose the file again" in html


def test_oversized_upload_returns_styled_413_and_safe_recovery(client, account, settings):
    _, workspace = account
    settings.INGESTION_LIMITS = {"bytes": 100}
    path = route("upload", workspace)
    response = client.post(path, {"name": "Private marker", "source": file(b"X" * 200)})
    assert response.status_code == 413
    assert response.headers["Content-Type"].startswith("text/html")
    html = response.content.decode()
    assert "<h1>Upload too large</h1>" in html and f'href="{path}"' in html
    assert "Private marker" not in html and "synthetic.csv" not in html


# ---------------------------------------------------------------- inspection and worksheet


def test_csv_inspection_shows_format_encoding_delimiter_counts_and_preview(client, account):
    user, workspace = account
    version = services.upload(user, workspace.pk, file(FREIGHT), "Inspect me")
    html = page(client, route("version", workspace, version))
    facts = section(html, "What we found in the file", "</dl>")
    assert "CSV" in facts and "Comma" in facts and "Text encoding" in facts
    assert f"<dd>{version.inspection['row_count']}</dd>" in facts
    assert f"<dd>{len(version.inspection['headers'])}</dd>" in facts
    assert 'role="region"' in html and 'tabindex="0"' in html
    assert html.count('<th scope="row">') >= len(version.inspection["preview"])
    assert "You've uploaded this exact file before" not in html


def test_duplicate_file_is_flagged_on_the_second_version(client, account):
    user, workspace = account
    services.upload(user, workspace.pk, file(), "First")
    second = services.upload(user, workspace.pk, file(), "Second")
    html = page(client, route("version", workspace, second))
    assert "You've uploaded this exact file before" in html


def test_xlsx_worksheet_selection_then_inline_switcher(client, account):
    user, workspace = account
    version = services.upload(
        user, workspace.pk, file(workbook(second=True), "two.xlsx"), "Workbook"
    )
    assert version.state == State.SELECT_SHEET
    html = page(client, route("version", workspace, version))
    worksheet_action = route("worksheet", workspace, version)
    form = form_for(html, worksheet_action)
    assert set(form["names"]) == {"csrfmiddlewaretoken", "worksheet"}
    assert "Choose the worksheet with your shipments" in html
    assert route("mapping", workspace, version) not in html
    sheet = version.inspection["worksheets"][0]
    assert client.post(worksheet_action, {"worksheet": sheet}).status_code == 302
    html = page(client, route("version", workspace, version))
    assert "Switching worksheets reads the file again" in html
    assert form_for(html, worksheet_action) and form_for(html, route("mapping", workspace, version))
    assert "XLSX" in section(html, "What we found in the file", "</dl>")


def test_invalid_worksheet_is_a_bound_400(client, account):
    user, workspace = account
    version = services.upload(
        user, workspace.pk, file(workbook(second=True), "two.xlsx"), "Workbook"
    )
    response = client.post(route("worksheet", workspace, version), {"worksheet": "Nope"})
    assert response.status_code == 400
    assert 'aria-invalid="true"' in response.content.decode()


def test_formula_cells_are_never_presented_as_accepted(client, account):
    user, workspace = account
    version = services.upload(
        user, workspace.pk, file(workbook(formula=True), "formula.xlsx"), "Formulas"
    )
    html = page(client, route("version", workspace, version))
    assert version.inspection["formula_cells"] > 0
    assert "can't be read" in html and "export values instead of formulas" in html


def test_untrusted_names_headers_and_cells_are_escaped(client, account):
    user, workspace = account
    version = services.upload(user, workspace.pk, file(HOSTILE), "<script>alert('name')</script>")
    html = page(client, route("version", workspace, version))
    assert "<script>alert(" not in html and "<b>Ship</b>" not in html
    assert "<img src=x" not in html and "onerror=" not in html.replace("onerror=&quot;", "")
    assert "&lt;script&gt;alert(&#x27;name&#x27;)&lt;/script&gt;" in html
    assert "&lt;b&gt;Ship&lt;/b&gt;" in html


# ---------------------------------------------------------------- mapping


def test_mapping_form_renders_every_backend_field_exactly_once(client, account):
    user, workspace = account
    version = services.upload(user, workspace.pk, file(FREIGHT), "Map me")
    html = page(client, route("version", workspace, version))
    form = form_for(html, route("mapping", workspace, version))
    expected = set(MappingForm(version=version).fields) | {"csrfmiddlewaretoken"}
    assert set(form["names"]) == expected
    multi = {"charge_basis": 4, "excluded_components": 3}
    for name, count in form["names"].items():
        assert count == multi.get(name, 1), name
    revision = form["attrs"]["revision"][0]
    assert revision["type"] == "hidden" and revision["value"] == version.inspection["revision"]
    radios = form["attrs"]["charge_basis"]
    assert not any("checked" in radio for radio in radios)  # never preselected on a first mapping
    assert "checked" not in form["attrs"]["shipper_confirmed"][0]
    assert all("checked" not in box for box in form["attrs"]["excluded_components"])


def test_mapping_labels_suggestions_and_required_markers(client, account):
    user, workspace = account
    version = services.upload(user, workspace.pk, file(FREIGHT), "Map me")
    html = page(client, route("version", workspace, version))
    form = section(html, "Match your columns", "Validate data")
    assert "Shipment ID" in form and "Fuel surcharge (charged to you)" in form
    assert form.count("Suggested<span") == len(version.inspection["suggestions"]["columns"])
    for name in ("column_shipment_id", "column_shipment_date", "column_origin_city"):
        assert re.search(rf'name="{name}"[^>]*required', form)
    currency = section(form, 'name="currency"', "</select>")
    assert ">USD<" in currency and ">Usd<" not in currency
    assert 'value="USD"' in currency  # backend values unchanged
    mode = section(form, 'name="mode_default"', "</select>")
    assert 'value="ltl">LTL (less than truckload)' in mode
    assert "Recommended" in form and "Financial" in form and "Optional" in form


def test_mapping_400_keeps_answers_and_opens_groups_with_errors(client, account):
    user, workspace = account
    version = services.upload(user, workspace.pk, file(FREIGHT), "Map me")
    body = mapping_body(version, charge_basis="inclusive")
    body["column_carrier"] = body["column_shipment_id"]  # one source column for two fields
    response = client.post(route("mapping", workspace, version), body)
    assert response.status_code == 400
    html = response.content.decode()
    assert "Check the mapping before validating" in html
    assert "A source column may identify only one canonical field." in html
    assert html.count('<details class="bz-map-group" open>') == 5  # non-field error opens all
    checked = re.search(r'<input type="radio"[^>]*value="inclusive"[^>]*>', html).group(0)
    assert "checked" in checked
    assert 'value="Synthetic export"' in html


def test_mapping_field_error_opens_only_its_group(client, account):
    user, workspace = account
    version = services.upload(user, workspace.pk, file(FREIGHT), "Map me")
    body = mapping_body(version, charge_basis="inclusive")
    body["column_carrier"] = "999"
    response = client.post(route("mapping", workspace, version), body)
    assert response.status_code == 400
    html = response.content.decode()
    groups = re.findall(r'<details class="bz-map-group"( open)?>', html)
    assert groups.count(" open") >= 1 and groups.count(" open") < 5
    assert "Needs correction" in html


def test_stale_mapping_revision_is_a_409_with_an_explanation(client, account):
    user, workspace = account
    version = services.upload(user, workspace.pk, file(FREIGHT), "Map me")
    body = mapping_body(version, charge_basis="inclusive")
    body["revision"] = "stale"
    response = client.post(route("mapping", workspace, version), body)
    assert response.status_code == 409
    html = response.content.decode()
    assert "That didn't go through." in html
    assert "The source preview changed." in html


def test_csrf_is_enforced_on_the_real_mapping_route(account):
    user, workspace = account
    version = services.upload(user, workspace.pk, file(FREIGHT), "Map me")
    strict = Client(enforce_csrf_checks=True)
    strict.force_login(user)
    assert (
        strict.post(route("mapping", workspace, version), mapping_body(version)).status_code == 403
    )


# ---------------------------------------------------------------- validation, review, finalize


@pytest.mark.django_db(transaction=True)
def test_review_with_exclusions_keeps_counts_apart_and_requires_acceptance(client, account):
    user, workspace = account
    client.post(route("upload", workspace), {"name": "Freight", "source": file(EXCEPTIONS)})
    version = DatasetVersion.objects.get()
    response = client.post(
        route("mapping", workspace, version), mapping_body(version, charge_basis="inclusive")
    )
    assert response.status_code == 302
    version.refresh_from_db()
    assert version.state == State.REVIEW
    html = page(client, route("version", workspace, version))
    records = section(html, 'id="records-title"', "</section>")
    assert f'<div class="bz-kpi-value">{version.raw_count}</div>' in records
    assert f'<div class="bz-kpi-value">{version.accepted_count}</div>' in records
    assert f'<div class="bz-kpi-value">{version.excluded_count}</div>' in records
    reasons = sum(version.validation["exclusions"].values())
    assert reasons == version.excluded_count
    assert f'<td class="text-end">{version.excluded_count}</td></tr></tfoot>' in records
    issues = section(html, 'id="issues-title"', "</section>")
    assert "don't add up to the excluded total" in issues
    assert "occurrence" in issues and "%" not in issues
    finalize = form_for(html, route("finalize", workspace, version))
    assert set(finalize["names"]) == {"csrfmiddlewaretoken", "review_token", "accept_exclusions"}
    assert finalize["attrs"]["review_token"][0]["value"] == str(version.job_id)
    assert "checked" not in finalize["attrs"]["accept_exclusions"][0]
    assert "Finalizing doesn't start an analysis or a report." in html
    coverage = section(html, 'id="coverage-title"', "</section>")
    assert "Available" in coverage and "Not available with this data" in coverage
    assert "%" not in coverage and "score" not in coverage.lower()

    refused = client.post(route("finalize", workspace, version), {"review_token": version.job_id})
    assert refused.status_code == 409
    assert "Review and explicitly accept the row exclusions." in refused.content.decode()
    stale = client.post(
        route("finalize", workspace, version),
        {"review_token": uuid4(), "accept_exclusions": "on"},
    )
    assert stale.status_code == 409
    assert "Validation changed." in stale.content.decode()
    done = client.post(
        route("finalize", workspace, version),
        {"review_token": version.job_id, "accept_exclusions": "on"},
    )
    assert done.status_code == 302
    html = page(client, route("version", workspace, version))
    assert f"Version {version.number} is ready" in html
    assert "exclusions accepted" in html and "This version is read-only" in html
    assert route("finalize", workspace, version) not in html
    assert route("mapping", workspace, version) not in html
    reprocess = form_for(html, route("reprocess", workspace, version))
    assert set(reprocess["names"]) == {"csrfmiddlewaretoken"}
    assert "/analytics/datasets/" not in html  # no analysis is started or deep-linked


@pytest.mark.django_db(transaction=True)
def test_blocking_issue_hides_finalize_and_recovers_after_remap(client, account):
    user, workspace = account
    client.post(route("upload", workspace), {"name": "Slash", "source": file(SLASH_DATES)})
    version = DatasetVersion.objects.get()
    scope = {"charge_basis": "inclusive", "period_start": "2026-07-01", "period_end": "2026-07-31"}

    def body(**options):
        return {**mapping_body(version, **scope, **options), "column_reported_freight_cost": "4"}

    assert client.post(route("mapping", workspace, version), body()).status_code == 302
    version.refresh_from_db()
    assert version.state == State.REVIEW and version.validation["blocked"]
    html = page(client, route("version", workspace, version))
    assert "This version can't be finalized yet" in html
    assert "Blocks finalizing" in html
    assert route("finalize", workspace, version) not in html
    assert form_for(html, route("mapping", workspace, version))
    assert 'id="change-mapping"' in html
    assert (
        client.post(route("mapping", workspace, version), body(date_order="mdy")).status_code == 302
    )
    version.refresh_from_db()
    assert version.state == State.REVIEW and not version.validation["blocked"]
    html = page(client, route("version", workspace, version))
    assert form_for(html, route("finalize", workspace, version))
    assert 'name="accept_exclusions"' not in html  # nothing excluded, nothing to accept


def test_pending_is_truthful_bounded_and_has_no_progress_figures(client, account):
    user, workspace = account
    version = services.upload(user, workspace.pk, file(FREIGHT), "Pending")
    DatasetVersion.objects.filter(pk=version.pk).update(
        state=State.PENDING, mapping={"columns": {}}, queued_at=timezone.now()
    )
    html = page(client, route("version", workspace, version))
    panel = section(html, 'id="pending-title"', "</section>")
    assert 'role="status"' in panel and "data-bz-poll" in html
    assert 'data-bz-version-state="pending"' in html
    assert not re.search(r"\d\s*%|\bminutes?\b|\beta\b|\bestimated\b", panel, re.IGNORECASE)
    assert f'href="{route("version", workspace, version)}">Check for results' in panel
    assert "Validation seems stuck?" in panel and form_for(html, route("retry", workspace, version))
    assert route("mapping", workspace, version) not in html
    assert route("finalize", workspace, version) not in html


def test_retry_while_still_running_is_declined_with_the_backend_message(client, account):
    user, workspace = account
    version = services.upload(user, workspace.pk, file(FREIGHT), "Pending")
    DatasetVersion.objects.filter(pk=version.pk).update(
        state=State.PENDING, mapping={"columns": {}}, queued_at=timezone.now()
    )
    response = client.post(route("retry", workspace, version))
    assert response.status_code == 409
    assert "Validation retry is unavailable" in response.content.decode()
    # The 409 page is served at the POST-only retry URL: polling must target the version page.
    assert f'data-bz-poll="{route("version", workspace, version)}"' in response.content.decode()


def test_failed_state_offers_retry_and_mapping_change(client, account):
    user, workspace = account
    version = services.upload(user, workspace.pk, file(FREIGHT), "Failed")
    submit(user, workspace, version, charge_basis="inclusive")
    DatasetVersion.objects.filter(pk=version.pk).update(
        state=State.FAILED, failure_code="processing_failed"
    )
    html = page(client, route("version", workspace, version))
    assert "Validation could not finish. Retry or contact support." in html
    assert form_for(html, route("retry", workspace, version))
    assert form_for(html, route("mapping", workspace, version))
    assert 'href="#change-mapping"' in html


def test_bound_form_for_an_unavailable_action_still_explains_itself(client, account):
    user, workspace = account
    version = services.upload(user, workspace.pk, file(FREIGHT), "Not review")
    response = client.post(route("finalize", workspace, version), {})
    assert response.status_code == 400
    html = response.content.decode()
    assert "This version can't be finalized now." in html
    assert route("finalize", workspace, version) not in html


# ---------------------------------------------------------------- vocabulary and history


def test_capability_names_match_the_dashboard_vocabulary():
    for key in DEFINITIONS:
        name = render_to_string("components/ingestion/capability_name.html", {"key": key}).strip()
        assert name == key.replace("_", " ").capitalize()


def test_every_canonical_field_has_a_business_label():
    for key in ALIASES:
        name = render_to_string("components/ingestion/field_name.html", {"key": key}).strip()
        assert name and name != key


def test_dataset_versions_mark_newest_latest_ready_and_action_needed(client, account):
    user, workspace = account
    version = services.upload(user, workspace.pk, file(), "History")
    DatasetVersion.objects.filter(pk=version.pk).update(
        state=State.READY,
        validation={"issues": [], "blocked": False, "exclusions": {}},
        validated_at=timezone.now(),
        ready_at=timezone.now(),
        raw_count=2,
        accepted_count=2,
    )
    services.upload(user, workspace.pk, file(FREIGHT), "History", dataset_id=version.dataset_id)
    html = page(client, reverse("ingestion:dataset", args=[workspace.pk, version.dataset_id]))
    assert html.count("Newest version") == 1
    assert "Latest ready" in html and "Action needed" in html
    assert "anything already produced from them, never change" in html


def test_version_page_query_count_is_bounded(client, account):
    user, workspace = account
    version = services.upload(user, workspace.pk, file(FREIGHT), "Queries")
    url = route("version", workspace, version)
    client.get(url)
    with CaptureQueriesContext(connection) as queries:
        assert client.get(url).status_code == 200
    assert len(queries) <= 15, [q["sql"] for q in queries]


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("commercial", [False, True])
def test_ready_page_respects_the_p8a_commercial_boundary(client, account, settings, commercial):
    # P8A closes raw analytical navigation in commercial mode. The ingestion
    # journey must not reopen it, and must never link to checkout or pricing.
    settings.COMMERCE_SANDBOX = commercial
    user, workspace = account
    client.post(route("upload", workspace), {"name": "Freight", "source": file(MINIMAL)})
    version = DatasetVersion.objects.get()
    client.post(route("mapping", workspace, version), mapping_body(version))
    version.refresh_from_db()
    assert version.state == State.REVIEW
    done = client.post(route("finalize", workspace, version), {"review_token": version.job_id})
    assert done.status_code == 302
    html = page(client, route("version", workspace, version))
    analyses = reverse("analytics:history", args=[workspace.pk])
    assert (f'href="{analyses}"' in html) is not commercial
    assert "/commercial/" not in html and "checkout" not in html.lower()
    # The dataset currency is a confirmed fact; prices and purchases are not shown here.
    assert not re.search(r"\bprice\b|purchase|\bbuy\b|\$\s?\d", html, re.I)
    assert "/analytics/datasets/" not in html  # never an analysis start link
