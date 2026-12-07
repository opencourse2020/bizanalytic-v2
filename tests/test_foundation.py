import logging
import sys

import pytest
from django.apps import apps
from django.core.files.storage import storages
from django.test import Client
from django.urls import reverse

from apps.core.logging import SafeFormatter
from apps.core.tasks import smoke


def test_initialization(settings):
    from config.asgi import application as asgi
    from config.wsgi import application as wsgi

    assert apps.ready and callable(asgi) and callable(wsgi)
    assert settings.ENVIRONMENT == "test"
    assert settings.AUTH_USER_MODEL == "accounts.User"


def test_liveness(client):
    url = reverse("core:live")
    assert url == "/health/live/"
    response = client.get(url)
    assert response.status_code == 200 and response.json() == {"status": "ok"}
    assert "no-store" in response["Cache-Control"]
    assert response["X-Frame-Options"] == "DENY"
    assert response["X-Content-Type-Options"] == "nosniff"
    assert client.head(url).content == b""
    assert client.post(url).status_code == 405


def test_landing(client):
    assert reverse("core:home") == "/"
    response = client.get("/")
    assert response.status_code == 200
    assert "core/home.html" in [t.name for t in response.templates]
    assert b"BizAnalytic V2" in response.content


def test_request_guards(client):
    assert client.get("/", HTTP_HOST="unexpected.invalid").status_code == 400
    assert Client(enforce_csrf_checks=True).post(reverse("admin:login")).status_code == 403
    for url in ("/media/data.csv", "/private/report.pdf", "/static/uploads/input.csv"):
        response = client.get(url)
        assert response.status_code == 404 and url.encode() not in response.content


@pytest.mark.parametrize("alias", ["default", "reports"])
def test_private_storage(alias, settings):
    storage = storages[alias]
    assert storage.location == str(
        settings.PRIVATE_ROOT / ("uploads" if alias == "default" else "reports")
    )
    with pytest.raises(ValueError, match="authorized"):
        storage.url("private.csv")


def test_log_redaction():
    try:
        raise ValueError("synthetic-sensitive-detail")
    except ValueError:
        record = logging.LogRecord(
            "django.request",
            logging.ERROR,
            "views.py",
            42,
            "synthetic-sensitive-path",
            (),
            sys.exc_info(),
        )
    output = SafeFormatter().format(record)
    assert "test ERROR django.request views:42" in output
    assert "ValueError" in output and "synthetic-sensitive" not in output


def test_eager_task():
    assert smoke.app.conf.task_always_eager
    assert smoke.app.conf.accept_content == ["json"]
    assert smoke.delay().get(timeout=2) == "ok"
