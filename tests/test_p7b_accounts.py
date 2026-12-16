"""P7B account lifecycle, shell and history on the project's actual routes (PostgreSQL).

The P4 views, forms and security behaviour are unchanged; these tests prove the P7B templates
render them accessibly: labels, autocomplete, error summaries, POST-only sign-out, generic
messages, and no secrets or tokens in page copy.
"""

import re
from urllib.parse import urlsplit

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.workspaces.models import Workspace

from .p5a_fixtures import MINIMAL

pytestmark = pytest.mark.django_db
PASSWORD = "test-P7B_Harbour-Lights^4"
EMAIL = "p7b.customer@example.invalid"


def customer(email=EMAIL):
    user = User.objects.create_user(email, PASSWORD, verified_at=timezone.now())
    return user, Workspace.objects.create(owner=user)


def ids(html):
    return re.findall(r'\sid="([^"]+)"', html)


def assert_page(html):
    found = ids(html)
    assert len(found) == len(set(found)), "duplicate ids"
    assert '<main id="main-content"' in html
    assert html.count("<h1") == 1
    assert 'content="noindex, nofollow"' in html


def field(html, name):
    match = re.search(rf'<input[^>]*\sname="{name}"[^>]*>', html)
    assert match, name
    tag = match.group(0)
    ident = re.search(r'\sid="([^"]+)"', tag).group(1)
    assert f'<label for="{ident}">' in html, f"{name} has no label"
    return tag


@pytest.mark.parametrize(
    ("route", "fields"),
    [
        (
            "accounts:register",
            {"email": "email", "password1": "new-password", "password2": "new-password"},
        ),
        ("accounts:login", {"username": "username", "password": "current-password"}),
        ("accounts:password_reset", {"email": "email"}),
        ("accounts:verify_resend", {"email": "email"}),
    ],
)
def test_signed_out_forms_are_labelled_and_autocomplete(client, route, fields):
    response = client.get(reverse(route))
    html = response.content.decode()
    assert response.status_code == 200
    assert_page(html)
    assert "csrfmiddlewaretoken" in html
    assert "bz-identity" in html and "bz-app-shell" not in html
    for name, autocomplete in fields.items():
        assert f'autocomplete="{autocomplete}"' in field(html, name)


def test_registration_errors_are_summarised_without_echoing_passwords(client):
    response = client.post(
        reverse("accounts:register"),
        {"email": "not-an-email", "password1": PASSWORD, "password2": PASSWORD + "x"},
    )
    html = response.content.decode()
    assert response.status_code == 200
    assert_page(html)
    assert 'role="alert"' in html and "data-bz-error-summary" in html
    assert 'aria-invalid="true"' in field(html, "email")
    assert 'href="#id_email"' in html and 'href="#id_password2"' in html
    assert PASSWORD not in html
    assert 'value="not-an-email"' in html


def test_failed_login_is_generic_and_keeps_next(client):
    user, _ = customer()
    response = client.post(
        reverse("accounts:login") + "?next=/workspace/",
        {"username": user.email, "password": "wrong-password", "next": "/workspace/"},
    )
    html = response.content.decode()
    assert "We couldn&#x27;t sign you in" in html or "We couldn't sign you in" in html
    assert 'name="next" value="/workspace/"' in html
    assert "wrong-password" not in html


def test_verify_page_never_prints_token_and_failure_is_generic(client):
    token = "synthetic-token-value-1234"
    path = reverse("accounts:verify", args=[token])
    page = client.get(path)
    assert page.status_code == 200 and token not in page.content.decode()
    failed = client.post(path, {"password": "wrong"})
    html = failed.content.decode()
    assert failed.status_code == 400
    assert token not in html
    assert "couldn&#x27;t verify this link" in html or "couldn't verify this link" in html
    assert reverse("accounts:verify_resend") in html
    assert_page(html)


def test_notices_stay_generic(client):
    check = client.get(reverse("accounts:check_email")).content.decode()
    assert "If the account is eligible" in check
    assert reverse("accounts:verify_resend") in check
    closed = client.get(reverse("accounts:closed")).content.decode()
    assert "Closure requested" in closed
    assert f'href="{reverse("accounts:login")}"' not in closed
    for html in (check, closed):
        assert_page(html)


def test_invalid_reset_link_offers_a_new_one(client):
    response = client.get(reverse("accounts:password_reset_confirm", args=["MQ", "bad-token"]))
    html = response.content.decode()
    assert "can&#x27;t be used" in html or "can't be used" in html
    assert "bad-token" not in html
    assert reverse("accounts:password_reset") in html


def test_valid_reset_link_renders_labelled_new_password_form(
    client, mailoutbox, django_capture_on_commit_callbacks
):
    customer()
    with django_capture_on_commit_callbacks(execute=True):
        client.post(reverse("accounts:password_reset"), {"email": EMAIL})
    link = urlsplit(mailoutbox[0].body.splitlines()[2])
    confirmation = client.get(link.path)
    html = client.get(confirmation.url).content.decode()
    assert_page(html)
    assert "bz-identity" in html and "Choose a new password" in html
    assert link.path.rstrip("/").rsplit("/", 1)[-1] not in html  # the token stays out of the page
    for name in ("new_password1", "new_password2"):
        assert 'autocomplete="new-password"' in field(html, name)
    done = client.post(
        confirmation.url, {"new_password1": PASSWORD + "-r", "new_password2": PASSWORD + "-r"}
    )
    notice = client.get(done.url).content.decode()
    assert "Password reset" in notice and f'href="{reverse("accounts:login")}"' in notice


def test_settings_shell_password_change_and_closure_pages(client):
    user, workspace = customer()
    client.force_login(user)
    settings_page = client.get(reverse("accounts:settings")).content.decode()
    assert_page(settings_page)
    assert "bz-app-shell" in settings_page
    assert user.email in settings_page and "Verified" in settings_page
    assert 'autocomplete="given-name"' in field(settings_page, "first_name")
    assert 'autocomplete="family-name"' in field(settings_page, "last_name")
    logout = reverse("accounts:logout")
    assert f'action="{logout}"' in settings_page and f'href="{logout}"' not in settings_page
    # P7B-CL-FINAL reconciliation (WORKSPACE_DASHBOARD_CONTRACT.md "Navigation and authority",
    # H5): an eligible owner's active workspace is supplied on account pages, so the shell links
    # to its datasets, and in the test environment app_features enables the three tool links.
    # Absence cases (suspended, none, staff, production) are separate tests below.
    assert f'href="{reverse("ingestion:history", args=[workspace.pk])}"' in settings_page
    for name in ("analytics:history", "reports:history", "opportunities:history"):
        assert f'href="{reverse(name, args=[workspace.pk])}"' in settings_page, name
    assert 'aria-current="page"' in settings_page

    change = client.get(reverse("accounts:password_change")).content.decode()
    assert_page(change)
    assert 'aria-current="true"' in change
    assert 'autocomplete="current-password"' in field(change, "old_password")
    assert 'autocomplete="new-password"' in field(change, "new_password1")

    close = client.get(reverse("accounts:close")).content.decode()
    assert_page(close)
    assert "btn-danger" in close and 'autocomplete="current-password"' in field(close, "password")
    wrong = client.post(reverse("accounts:close"), {"password": "wrong"})
    assert "Enter your current password." in wrong.content.decode()
    assert User.objects.get(pk=user.pk).closure_requested_at is None


def test_profile_save_and_password_change_complete(client):
    user, _ = customer()
    client.force_login(user)
    saved = client.post(reverse("accounts:settings"), {"first_name": "Sam", "last_name": "Rivera"})
    assert saved.status_code == 302
    page = client.get(reverse("accounts:settings")).content.decode()
    assert 'value="Sam"' in page and "Sam Rivera" in page  # account menu shows the display name
    done = client.post(
        reverse("accounts:password_change"),
        {
            "old_password": PASSWORD,
            "new_password1": PASSWORD + "-2",
            "new_password2": PASSWORD + "-2",
        },
    )
    assert done.status_code == 302
    notice = client.get(done.url).content.decode()
    assert "Password changed" in notice and "bz-app-shell" in notice


def test_logout_is_post_only(client):
    user, _ = customer()
    client.force_login(user)
    assert client.get(reverse("accounts:logout")).status_code == 405
    response = client.post(reverse("accounts:logout"))
    assert response.status_code == 302
    assert urlsplit(response.url).path == reverse("accounts:login")


def test_workspace_dashboard_actual_route_is_explicit_empty_state(client):
    # P7B-CL-FINAL reconciliation (WORKSPACE_DASHBOARD_CONTRACT.md "Frontend integration"): the
    # adapter now supplies dashboard with datasets_total 0 and no version, so the actual route
    # shows the explicit first-upload state instead of the pre-adapter neutral prompt, and the
    # navigation shows the features app_features permits in the test environment. The neutral
    # fallback for a missing dashboard context stays covered in tests/test_p7b_dashboard.py.
    user, workspace = customer()
    client.force_login(user)
    response = client.get(reverse("workspaces:home"))
    html = response.content.decode()
    assert response.status_code == 200
    assert_page(html)
    assert workspace.name in html
    assert response.context["dashboard"]["datasets_total"] == 0
    assert "Upload your first freight dataset" in html
    assert "Upload freight data or continue where you left off" not in html
    assert "Data readiness" not in html and "Next step" in html
    assert f'href="{reverse("ingestion:upload", args=[workspace.pk])}"' in html
    assert f'href="{reverse("ingestion:history", args=[workspace.pk])}"' in html
    for name in ("analytics:history", "reports:history", "opportunities:history"):
        assert f'href="{reverse(name, args=[workspace.pk])}"' in html, name
    assert "No saved reports yet" in html  # reports enabled, successful empty history
    assert "temporarily unavailable" not in html
    for banned in ("$118", "annualized", "savings"):
        assert banned not in html.lower()


def test_production_hides_tool_navigation_but_keeps_datasets(client, settings):
    user, workspace = customer()
    client.force_login(user)
    settings.ENVIRONMENT = "production"
    for route in ("workspaces:home", "accounts:settings"):
        html = client.get(reverse(route)).content.decode()
        assert f'href="{reverse("ingestion:history", args=[workspace.pk])}"' in html, route
        for name in ("analytics:history", "reports:history", "opportunities:history"):
            assert reverse(name, args=[workspace.pk]) not in html, (route, name)
        assert 'id="recent-reports-title"' not in html  # no report card when the flag is off
    for name in ("analytics:history", "reports:history", "opportunities:history"):
        assert client.get(reverse(name, args=[workspace.pk])).status_code == 404


def test_settings_without_an_accessible_workspace(client):
    user, workspace = customer()
    Workspace.objects.filter(pk=workspace.pk).update(status=Workspace.Status.SUSPENDED)
    client.force_login(user)
    response = client.get(reverse("accounts:settings"))
    html = response.content.decode()
    assert response.status_code == 200 and response.context["workspace"] is None
    assert_page(html)
    assert f"/workspace/{workspace.pk}/" not in html  # no link into the suspended workspace
    assert client.get(reverse("workspaces:detail", args=[workspace.pk])).status_code == 404

    lone = User.objects.create_user(
        "lone.p7b@example.invalid", PASSWORD, verified_at=timezone.now()
    )
    client.force_login(lone)
    response = client.get(reverse("accounts:settings"))
    html = response.content.decode()
    assert response.status_code == 200 and response.context["workspace"] is None
    assert "/workspace/" not in html.replace('href="/workspace/"', "")
    assert not any(response.context["app_features"].values())


def test_staff_receive_no_customer_workspace_navigation(client):
    user, workspace = customer()
    User.objects.filter(pk=user.pk).update(is_staff=True)
    client.force_login(User.objects.get(pk=user.pk))
    response = client.get(reverse("accounts:settings"))
    html = response.content.decode()
    assert response.context["workspace"] is None
    assert f"/workspace/{workspace.pk}/" not in html
    assert client.get(reverse("workspaces:detail", args=[workspace.pk])).status_code in (302, 404)


def test_other_workspace_is_not_disclosed(client):
    user, workspace = customer()
    other, other_ws = customer("other.p7b@example.invalid")
    client.force_login(user)
    assert client.get(reverse("workspaces:detail", args=[other_ws.pk])).status_code == 404
    assert client.get(reverse("ingestion:history", args=[other_ws.pk])).status_code == 404


def test_dataset_history_actual_routes(client, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path / "private"
    user, workspace = customer()
    client.force_login(user)
    empty = client.get(reverse("ingestion:history", args=[workspace.pk])).content.decode()
    assert_page(empty)
    assert "No datasets yet" in empty
    upload = SimpleUploadedFile("synthetic.csv", MINIMAL, content_type="application/octet-stream")
    response = client.post(
        reverse("ingestion:upload", args=[workspace.pk]),
        {"name": "P7B synthetic dataset", "source": upload},
    )
    assert response.status_code == 302
    listed = client.get(reverse("ingestion:history", args=[workspace.pk])).content.decode()
    assert_page(listed)
    assert "P7B synthetic dataset" in listed and 'aria-current="page"' in listed
    dataset_url = re.search(r'href="(/workspace/\d+/datasets/\d+/)"', listed).group(1)
    detail = client.get(dataset_url).content.decode()
    assert_page(detail)
    assert "Version 1" in detail and "bz-chip" in detail
    # Inside the Datasets section, the nav marks the section, not the page.
    assert 'aria-current="true">' in detail
