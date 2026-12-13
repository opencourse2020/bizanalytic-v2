import os
import re
import secrets
import subprocess
import sys

import pytest


@pytest.fixture
def deployment(tmp_path):
    return {
        **{k: v for k, v in os.environ.items() if k in ("SYSTEMROOT", "PATH", "TEMP", "TMP")},
        "DJANGO_SECRET_KEY": secrets.token_urlsafe(64),
        "DJANGO_ALLOWED_HOSTS": "demo.invalid",
        "PUBLIC_CANONICAL_ORIGIN": "https://demo.invalid",
        "DJANGO_DEBUG": "1",
        "POSTGRES_DB": "synthetic",
        "POSTGRES_USER": "synthetic",
        "POSTGRES_PASSWORD": secrets.token_urlsafe(),
        "POSTGRES_HOST": "127.0.0.1",
        "POSTGRES_PORT": "55432",
        "CELERY_BROKER_URL": "redis://127.0.0.1:56379/0",
        "STATIC_ROOT": str(tmp_path / "staticfiles"),
        "PRIVATE_ROOT": str(tmp_path / "private"),
    }


def check(env, stage):
    return subprocess.run(
        [
            sys.executable,
            "manage.py",
            "check",
            "--deploy",
            f"--settings=config.settings.{stage}",
        ],
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )


@pytest.mark.parametrize("stage", ["staging", "production"])
def test_secure_deployment(deployment, stage):
    result = check(deployment, stage)
    assert result.returncode == 0, result.stderr
    # Extending HSTS to other hosts and preload require a domain review in P10.
    assert sorted(re.findall(r"\(([\w.]+\.\w\d+)\)", result.stderr)) == [
        "security.W005",
        "security.W021",
    ], result.stderr
    assert "2 issues (0 silenced)" in result.stderr


@pytest.mark.parametrize(
    ("key", "value", "error"),
    [
        ("PUBLIC_CANONICAL_ORIGIN", "", "PUBLIC_CANONICAL_ORIGIN"),
        ("PUBLIC_CANONICAL_ORIGIN", "http://demo.invalid", "PUBLIC_CANONICAL_ORIGIN"),
        ("PUBLIC_CANONICAL_ORIGIN", "https://user@demo.invalid/path", "PUBLIC_CANONICAL_ORIGIN"),
        ("PUBLIC_CONTACT_EMAIL", "invalid", "PUBLIC_CONTACT_EMAIL"),
        ("DJANGO_SECRET_KEY", "", "Missing DJANGO_SECRET_KEY"),
        ("POSTGRES_PASSWORD", "", "Missing POSTGRES_PASSWORD"),
        ("CELERY_BROKER_URL", "", "Missing CELERY_BROKER_URL"),
        ("DJANGO_ALLOWED_HOSTS", "*", "Explicit hostnames"),
        ("PRIVATE_ROOT", "static/internal", "Separate private"),
    ],
)
def test_invalid_configuration(deployment, key, value, error):
    deployment[key] = value
    result = check(deployment, "production")
    assert result.returncode and error in result.stderr
