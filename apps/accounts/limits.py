from datetime import timedelta

from django.db.models import F
from django.shortcuts import render
from django.utils import timezone
from django.utils.crypto import salted_hmac

from .models import IdentityRateBucket

WINDOW_SECONDS = 900


def allow_attempt(scope, value, limit):
    now = timezone.now()
    epoch = int(now.timestamp())
    window_start = now.replace(microsecond=0) - timedelta(seconds=epoch % WINDOW_SECONDS)
    key = salted_hmac(f"bizanalytic-limit:{scope}", value, algorithm="sha256").hexdigest()
    bucket, created = IdentityRateBucket.objects.get_or_create(key=key, window_start=window_start)
    if created:
        return True
    return bool(
        IdentityRateBucket.objects.filter(pk=bucket.pk, attempts__lt=limit).update(
            attempts=F("attempts") + 1
        )
    )


class IdentityRateLimitMiddleware:
    # REMOTE_ADDR is trusted server metadata. Forwarding headers are user input.
    limits = {
        "admin:login": 20,
        "accounts:login": 20,
        "accounts:register": 10,
        "accounts:verify_resend": 10,
        "accounts:verify": 20,
        "accounts:password_reset": 10,
        "accounts:password_reset_confirm": 20,
        "accounts:password_change": 15,
        "accounts:close": 10,
    }

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_view(self, request, view, args, kwargs):
        route = request.resolver_match.view_name
        if route == "accounts:verify_confirm":
            route = "accounts:verify"
        if request.method == "POST" and route in self.limits:
            peer = request.META.get("REMOTE_ADDR") or "unknown"
            if not allow_attempt(route, peer, self.limits[route]):
                response = render(request, "429.html", status=429)
                response["Referrer-Policy"] = "no-referrer"
                response["Retry-After"] = str(WINDOW_SECONDS)
                response["Cache-Control"] = "no-store"
                return response
        return None
