from django.http import Http404
from django.utils.deprecation import MiddlewareMixin

from .services import enabled


class SandboxEvidenceBoundary(MiddlewareMixin):
    def process_view(self, request, view, args, kwargs):
        match = request.resolver_match
        if enabled() and (
            match.namespace in {"optimization", "opportunities", "interpretation"}
            or match.view_name in {"analytics:history", "reports:generate", "reports:history"}
        ):
            raise Http404
