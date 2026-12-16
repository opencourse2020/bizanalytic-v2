from django.conf import settings
from django.http import Http404

from apps.workspaces.access import private_tools_available

VERSION = "report-1"
PDF_VERSION = "pdf-1"
DIAGNOSTIC = "diagnostic"
ADVANCED = "advanced"
KINDS = ((DIAGNOSTIC, "Freight diagnostic"), (ADVANCED, "Advanced freight report"))


def require_access(kind):
    """The phase verification policy. Commercial entitlements belong to P8."""
    if not private_tools_available() or kind not in dict(KINDS):
        raise Http404
    if kind == ADVANCED and getattr(settings, "REPORTS_VERIFY_ADVANCED", False) is not True:
        raise Http404
