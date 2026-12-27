from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from apps.analytics import services
from apps.analytics.models import AnalyticalRun
from apps.commerce.models import Delivery, DiagnosticUse, Purchase

from .test_p5b_runs import queued
from .test_p5b_runs import ready as ready

pytestmark = pytest.mark.django_db(transaction=True)


def test_negotiated_commercial_lifecycle(ready, client, monkeypatch, settings):
    user, ws, dataset, number = ready
    settings.COMMERCE_SANDBOX = True
    settings.DIAGNOSTIC_ALLOWANCE = 1
    client.force_login(user)
    preparation = client.get(reverse("analytics:start", args=[ws, dataset, number]))
    assert preparation.context["commercial_mode"] is True
    assert preparation.context["commercial_access"] == {"remaining_diagnostics": 1, "reports": []}
    run, tasks = queued(ready, monkeypatch)
    status = reverse("analytics:detail", args=[ws, run.pk])
    assert client.get(status).json() == {"analysis": run.pk, "state": "queued"}
    pending = client.get(status, HTTP_ACCEPT="text/html")
    assert pending.status_code == 200 and not pending.context["retry_available"]
    assert pending.context["next_url"] is None
    assert "Accept" in pending["Vary"] and "no-store" in pending["Cache-Control"]
    AnalyticalRun.objects.filter(pk=run.pk).update(queued_at=timezone.now() - timedelta(minutes=6))
    assert client.get(status, HTTP_ACCEPT="text/html").context["retry_available"]
    assert services.execute(tasks[0]) == "complete"
    offer = reverse("commerce:offer", args=[ws, run.pk])
    assert client.get(status, HTTP_ACCEPT="application/json").url == offer
    terminal = client.get(status, HTTP_ACCEPT="text/html")
    assert terminal.status_code == 200 and terminal.context["next_url"] == offer
    assert terminal.context["metrics"] == {} and not terminal.context["retry_available"]
    assert client.head(status, HTTP_ACCEPT="text/html").status_code == 200
    assert not any(model.objects.exists() for model in (Purchase, DiagnosticUse, Delivery))


@pytest.mark.parametrize("allowance", [None, 0, 1])
def test_version_specific_report_access(ready, client, settings, allowance):
    from apps.commerce.services import diagnostic

    user, ws, dataset, number = ready
    settings.COMMERCE_SANDBOX = True
    settings.DIAGNOSTIC_ALLOWANCE = allowance
    client.force_login(user)
    start = reverse("analytics:start", args=[ws, dataset, number])
    initial = client.get(start).context["commercial_access"]
    assert initial == {"remaining_diagnostics": allowance, "reports": []}
    if allowance:
        run = services.start(*ready)
        report = diagnostic(user, ws, run.pk)
        access = client.get(start).context["commercial_access"]
        assert access == {
            "remaining_diagnostics": 0,
            "reports": [
                {"kind": "diagnostic", "url": reverse("reports:detail", args=[ws, report.pk])}
            ],
        }
        assert DiagnosticUse.objects.count() == 1
