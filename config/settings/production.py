from urllib.parse import urlsplit

from django.core.exceptions import ImproperlyConfigured, ValidationError
from django.core.validators import URLValidator

from .deployed import *  # noqa: F403
from .deployed import PUBLIC_CANONICAL_ORIGIN

ENVIRONMENT = "production"

try:
    URLValidator(schemes=["https"])(PUBLIC_CANONICAL_ORIGIN)
    origin = urlsplit(PUBLIC_CANONICAL_ORIGIN)
    if (
        origin.scheme != "https"
        or not origin.hostname
        or origin.username is not None
        or PUBLIC_CANONICAL_ORIGIN != f"https://{origin.netloc}"
        or origin.port == 0
    ):
        raise ValueError
except (ValidationError, ValueError) as exc:
    raise ImproperlyConfigured(
        "Configure PUBLIC_CANONICAL_ORIGIN as an explicit HTTPS origin"
    ) from exc
