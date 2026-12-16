from urllib.parse import urlsplit

import stripe
from django.conf import settings
from django.urls import reverse


class Unavailable(Exception):
    pass


def client():
    key = settings.STRIPE_TEST_SECRET
    if not key.startswith("sk_test_"):
        raise Unavailable("sandbox_unconfigured")
    return stripe.StripeClient(key, max_network_retries=1)


def create(attempt):
    order = attempt.purchase
    path = reverse("commerce:status", args=[order.workspace_id, order.pk])
    origin = urlsplit(settings.COMMERCE_RETURN_ORIGIN)
    if (
        not origin.hostname
        or origin.username is not None
        or origin.password is not None
        or origin.path not in ("", "/")
        or origin.query
        or origin.fragment
        or (
            origin.scheme != "https"
            and not (
                origin.scheme == "http" and origin.hostname in ("localhost", "127.0.0.1", "::1")
            )
        )
    ):
        raise Unavailable("invalid_return_origin")
    destination = origin._replace(path=path).geturl()
    api = client().v1
    price = api.prices.retrieve(order.price)
    if (
        price.id != order.price
        or price.livemode is not False
        or not price.active
        or price.type != "one_time"
        or price.currency != order.currency
        or price.unit_amount != order.minor_units
        or price.billing_scheme != "per_unit"
        or getattr(price, "transform_quantity", None)
        or getattr(price, "custom_unit_amount", None)
    ):
        raise Unavailable("sandbox_price_mismatch")
    result = api.checkout.sessions.create(
        {
            "mode": "payment",
            "payment_method_types": ["card"],
            "currency": order.currency,
            "line_items": [{"price": order.price, "quantity": 1}],
            "client_reference_id": str(order.pk),
            "metadata": {"attempt": str(attempt.pk)},
            "success_url": destination,
            "cancel_url": destination,
            "adaptive_pricing": {"enabled": False},
        },
        options={"idempotency_key": str(attempt.pk)},
    )
    if (
        not isinstance(result.url, str)
        or not isinstance(result.id, str)
        or not result.id.startswith("cs_test_")
        or result.livemode is not False
        or urlsplit(result.url).netloc != "checkout.stripe.com"
        or urlsplit(result.url).scheme != "https"
    ):
        raise Unavailable("invalid_provider_response")
    return result.id, result.url


def retrieve(session):
    result = client().v1.checkout.sessions.retrieve(session, {"expand": ["line_items"]})
    return result.to_dict(recursive=True)


def verify(raw, signature):
    if not settings.STRIPE_TEST_WEBHOOK_SECRET:
        raise Unavailable("webhook_unconfigured")
    return stripe.Webhook.construct_event(
        raw, signature, settings.STRIPE_TEST_WEBHOOK_SECRET, tolerance=300
    ).to_dict(recursive=True)
