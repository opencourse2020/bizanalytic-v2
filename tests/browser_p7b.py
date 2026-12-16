"""Actual-route browser acceptance. See the P7B backend report for the isolated command."""

import os
import ssl
import subprocess
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from secrets import token_urlsafe
from threading import Thread
from urllib.parse import urlsplit
from wsgiref.simple_server import WSGIRequestHandler, make_server

import pytest
from django.contrib.staticfiles.handlers import StaticFilesHandler
from django.core import mail
from django.core.wsgi import get_wsgi_application
from django.db import connections
from django.urls import reverse
from kombu.exceptions import OperationalError

from apps.accounts.models import User
from apps.analytics.models import AnalyticalRun
from apps.commerce.models import DiagnosticUse, Offer, Purchase
from apps.ingestion.models import DatasetVersion
from apps.ingestion.tasks import validate_version

from .p5a_fixtures import EXCEPTIONS, workbook


def persisted(read):
    # Playwright runs its own event loop. Inspect committed state on a separate connection.
    def inspect():
        try:
            return read()
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=1) as executor:
        return executor.submit(inspect).result()


@contextmanager
def serve(tls=None):
    class QuietHandler(WSGIRequestHandler):
        def get_environ(self):
            environ = super().get_environ()
            if isinstance(self.connection, ssl.SSLSocket):
                environ["HTTPS"] = "on"
            return environ

        def log_message(self, *args):
            # Identity link paths must never be printed by the acceptance server.
            pass

    with make_server(
        "127.0.0.1", 0, StaticFilesHandler(get_wsgi_application()), handler_class=QuietHandler
    ) as server:
        if tls is not None:
            server.socket = tls.wrap_socket(server.socket, server_side=True)
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            yield f"{'https' if tls else 'http'}://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            worker.join()


@pytest.fixture
def application_origin(transactional_db):
    with serve() as origin:
        yield origin


def test_customer_forms_in_chromium(application_origin, settings, tmp_path, monkeypatch):
    from playwright.sync_api import Error, sync_playwright

    settings.IDENTITY_ORIGIN = application_origin
    settings.MEDIA_ROOT = tmp_path / "uploads"
    email = "browser-owner@example.invalid"
    password, replacement, changed = (token_urlsafe(24) for _ in range(3))
    with sync_playwright() as tool:
        with tool.chromium.launch(channel="chrome") as browser:
            page = browser.new_page()
            page.set_default_timeout(8000)

            def visit(name, *args):
                return page.goto(application_origin + reverse(name, args=args))

            def fill(name, value):
                page.locator(f'[name="{name}"]').fill(value)

            @contextmanager
            def submitted(expected=302):
                with page.expect_response(
                    lambda response: response.request.method == "POST"
                ) as post:
                    yield
                response = post.value
                fields = response.request.all_headers()
                assert response.status == expected
                assert fields["origin"] == application_origin
                assert urlsplit(fields["referer"]).netloc == urlsplit(application_origin).netloc

            def submit(selector='form:not([action$="/logout/"]) button:visible', expected=302):
                with submitted(expected):
                    page.locator(selector).first.click()
                page.wait_for_load_state()

            def mail_link(subject):
                message = next(m for m in reversed(mail.outbox) if subject in m.subject.lower())
                return next(
                    line.strip() for line in message.body.splitlines() if application_origin in line
                )

            def open_identity_link(link, expected_form):
                # Playwright navigation errors and pytest assertion diffs can include the raw URL.
                try:
                    page.goto(link)
                    clean_path = urlsplit(page.url).path
                    token = urlsplit(link).path.rstrip("/").rsplit("/", 1)[-1]
                    safe = (
                        expected_form in clean_path
                        and token not in page.url
                        and token not in page.content()
                    )
                except Error:
                    pytest.fail("Identity link navigation failed", pytrace=False)
                if not safe:
                    pytest.fail("Expected a token-free identity form", pytrace=False)

            def login(secret):
                visit("accounts:login")
                fill("username", email)
                fill("password", secret)
                submit()
                assert urlsplit(page.url).path == reverse("workspaces:home")

            visit("accounts:register")
            fill("email", email)
            fill("password1", password)
            fill("password2", password)
            submit()
            link = mail_link("verify")
            visit("accounts:verify_resend")
            fill("email", email)
            submit()
            open_identity_link(link, "/account/verify/confirm/")
            fill("password", password)
            submit()
            assert persisted(lambda: User.objects.get(email=email)).verified_at
            login(password)
            visit("accounts:settings")
            fill("first_name", "Synthetic")
            submit()
            assert persisted(lambda: User.objects.get(email=email)).first_name == "Synthetic"
            submit('form[action$="/logout/"] button:visible')
            assert urlsplit(visit("workspaces:home").url).path == reverse("accounts:login")
            visit("accounts:password_reset")
            fill("email", email)
            submit()
            reset = mail_link("password")
            open_identity_link(reset, "/set-password/")
            fill("new_password1", replacement)
            fill("new_password2", replacement)
            submit()
            login(replacement)
            visit("accounts:password_change")
            fill("old_password", replacement)
            fill("new_password1", changed)
            fill("new_password2", changed)
            submit()
            owner = persisted(lambda: User.objects.get(email=email))
            assert owner.check_password(changed)
            ws = persisted(lambda: owner.workspace.pk)

            def upload(name, data, mime):
                visit("ingestion:upload", ws)
                fill("name", "Synthetic browser dataset")
                page.locator('[name="source"]').set_input_files(
                    {"name": name, "mimeType": mime, "buffer": data}
                )
                submit()

            upload("synthetic.csv", EXCEPTIONS, "text/csv")
            version = persisted(lambda: DatasetVersion.objects.latest("pk"))
            fill("source_label", "Synthetic")
            fill("period_start", "2026-09-01")
            fill("period_end", "2026-09-30")
            page.locator('[name="currency"]').select_option("USD")
            # P7C renders the charge basis as radio cards (P7C-H10).
            page.locator('[name="charge_basis"][value="inclusive"]').check()
            page.locator('[name="mode_default"]').select_option("truckload")
            page.locator('[name="shipper_confirmed"]').check()

            def queue_unavailable(*args, **kwargs):
                raise OperationalError("Synthetic queue interruption")

            with monkeypatch.context() as fault:
                fault.setattr(validate_version, "apply_async", queue_unavailable)
                submit('form[action$="/mapping/"] button')
            persisted(version.refresh_from_db)
            assert version.state == "failed"
            submit('form[action$="/retry/"] button')
            persisted(version.refresh_from_db)
            assert version.state == "review" and version.excluded_count > 0
            submit('form[action$="/finalize/"] button', 409)
            page.locator('[name="accept_exclusions"]').check()
            submit('form[action$="/finalize/"] button')
            persisted(version.refresh_from_db)
            assert version.state == "ready"
            settings.COMMERCE_SANDBOX = True
            settings.DIAGNOSTIC_ALLOWANCE = 1
            persisted(
                lambda: Offer.objects.create(
                    price="price_browser_fixture", currency="usd", minor_units=4900, active=True
                )
            )
            visit("analytics:start", ws, version.dataset_id, version.number)
            token = page.locator(
                'form:not([action$="/logout/"]) [name="csrfmiddlewaretoken"]'
            ).first.get_attribute("value")
            page.locator('[name="confirm"]').check()
            submit()
            run = persisted(lambda: AnalyticalRun.objects.get(version=version))
            preflight = visit("commerce:offer", ws, run.pk).json()
            assert (
                preflight["dataset_version"] == version.pk
                and preflight["offer"]["minor_units"] == 4900
            )
            assert preflight["remaining_diagnostics"] == 1
            with submitted(200):
                result = page.evaluate(
                    """async ({url, token}) => {
                        const body = new URLSearchParams({csrfmiddlewaretoken: token});
                        const response = await fetch(url, {method: "POST", body});
                        return await response.json();
                    }""",
                    {"url": reverse("commerce:diagnostic", args=[ws, run.pk]), "token": token},
                )
            assert (
                visit("commerce:delivery", ws, run.pk, "diagnostic").json()["state"] == "complete"
            )
            assert page.goto(application_origin + result["report_url"]).status == 200
            assert persisted(DiagnosticUse.objects.count) == 1 and not persisted(
                Purchase.objects.exists
            )
            settings.COMMERCE_SANDBOX = False
            visit("ingestion:version", ws, version.dataset_id, version.number)
            # P7C keeps reprocess inside a disclosure on the ready page (P7C-H10).
            page.locator('details:has(form[action$="/reprocess/"]) > summary').click()
            submit('form[action$="/reprocess/"] button')
            assert persisted(lambda: version.dataset.versions.count()) == 2
            upload(
                "synthetic.xlsx",
                workbook(second=True),
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            xlsx = persisted(lambda: DatasetVersion.objects.latest("pk"))
            assert xlsx.state == "select_sheet"
            page.locator('[name="worksheet"]').select_option("Shipments")
            submit('form[action$="/worksheet/"] button')
            persisted(xlsx.refresh_from_db)
            assert xlsx.state == "mapping"
            visit("accounts:close")
            fill("password", changed)
            submit()
            persisted(owner.refresh_from_db)
            assert owner.closure_requested_at and not owner.is_active
            print("Chromium", browser.version, "passed account and ingestion form workflows")


def test_same_origin_post_over_tls(transactional_db, tmp_path):
    """Local CA trusted only by a disposable Firefox installation and profile."""
    from playwright.sync_api import sync_playwright

    def openssl(*args):
        if args[0] == "req":
            args = ("req", "-config", "openssl.cnf", *args[1:])
        subprocess.run(["openssl", *args], cwd=tmp_path, check=True, capture_output=True)

    (tmp_path / "openssl.cnf").write_text("[req]\ndistinguished_name=dn\n[dn]\n")

    openssl(
        "req",
        "-x509",
        "-newkey",
        "rsa:2048",
        "-nodes",
        "-days",
        "1",
        "-subj",
        "/CN=Isolated P7B test CA",
        "-addext",
        "basicConstraints=critical,CA:TRUE",
        "-keyout",
        "ca.key",
        "-out",
        "ca.crt",
    )
    openssl(
        "req",
        "-new",
        "-newkey",
        "rsa:2048",
        "-nodes",
        "-subj",
        "/CN=127.0.0.1",
        "-keyout",
        "server.key",
        "-out",
        "server.csr",
    )
    (tmp_path / "extensions").write_text(
        "subjectAltName=IP:127.0.0.1\nextendedKeyUsage=serverAuth\nbasicConstraints=critical,CA:FALSE\n"
    )
    openssl(
        "x509",
        "-req",
        "-in",
        "server.csr",
        "-CA",
        "ca.crt",
        "-CAkey",
        "ca.key",
        "-CAcreateserial",
        "-days",
        "1",
        "-extfile",
        "extensions",
        "-out",
        "server.crt",
    )
    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    tls.load_cert_chain(tmp_path / "server.crt", tmp_path / "server.key")
    with serve(tls) as origin, sync_playwright() as tool:
        profile = tmp_path / "browser-profile"
        profile.mkdir()
        ca = tmp_path / "ca.crt"
        # Mozilla certutil operates on a disposable NSS database, not the OS trust store.
        certutil = os.environ.get("P7B_NSS_CERTUTIL")
        if certutil:
            subprocess.run([certutil, "-N", "--empty-password", "-d", f"sql:{profile}"], check=True)
            subprocess.run(
                [
                    certutil,
                    "-A",
                    "-d",
                    f"sql:{profile}",
                    "-n",
                    "P7B test CA",
                    "-t",
                    "C,,",
                    "-i",
                    str(ca),
                ],
                check=True,
            )
        else:
            subprocess.run(
                [
                    "docker",
                    "run",
                    "--rm",
                    "--mount",
                    f"type=bind,source={profile},target=/profile",
                    "--mount",
                    f"type=bind,source={ca},target=/sample-ca.crt,readonly",
                    "--entrypoint",
                    "sh",
                    "postgres:17-alpine",
                    "-ec",
                    "apk add --no-cache nss-tools >/dev/null && certutil -N --empty-password -d sql:/profile "
                    "&& certutil -A -d sql:/profile -n P7B -t C,, -i /sample-ca.crt",
                ],
                check=True,
            )
        with tool.firefox.launch_persistent_context(str(profile)) as context:
            page = context.new_page()
            response = page.goto(origin + reverse("accounts:password_reset"))
            assert response.status == 200 and response.headers["referrer-policy"] == "same-origin"
            assert page.evaluate("window.isSecureContext")
            page.locator('[name="email"]').fill("tls-check@example.invalid")
            with page.expect_response(lambda r: r.request.method == "POST") as observed:
                page.locator("form button").click()
            post = observed.value
            assert post.status == 302
            headers = post.request.all_headers()
            assert headers["origin"] == origin and headers["referer"] == origin + reverse(
                "accounts:password_reset"
            )
            print("Firefox HTTPS same-origin POST passed", context.browser.version)
