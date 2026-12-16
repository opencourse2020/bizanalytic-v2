from django.conf import settings
from django.http import Http404

from apps.commerce.services import enabled
from apps.workspaces.access import private_tools_available

VERSION = "report-1"
PDF_VERSION = "pdf-1"
DIAGNOSTIC = "diagnostic"
ADVANCED = "advanced"
KINDS = ((DIAGNOSTIC, "Freight diagnostic"), (ADVANCED, "Advanced freight report"))


def require_access(kind):
    """Limit private report services to authorized local and test workflows."""
    if not private_tools_available() or kind not in dict(KINDS):
        raise Http404
    if (
        kind == ADVANCED
        and not enabled()
        and getattr(settings, "REPORTS_VERIFY_ADVANCED", False) is not True
    ):
        raise Http404
