from pathlib import Path
from uuid import UUID

from django.core.files.storage import storages
from django.http import FileResponse, Http404

from .access import require_workspace

PRIVATE_AREAS = {"upload": "default", "report": "reports"}


def download_private_file(user, *, workspace_id, area, storage_id):
    """Serve trusted record metadata after the calling view checks its business entitlement."""
    if type(workspace_id) is not int or workspace_id < 1:
        raise Http404
    if not isinstance(area, str) or area not in PRIVATE_AREAS or not isinstance(storage_id, UUID):
        raise Http404
    workspace = require_workspace(user, workspace_id)
    storage = storages[PRIVATE_AREAS[area]]
    root = Path(storage.location).resolve()
    folder = root / str(workspace.pk)
    path = folder / storage_id.hex
    try:
        # Storage directories must be writable only by trusted application processes.
        if path.resolve(strict=True) != path or not path.is_file():
            raise Http404
        stream = path.open("rb")
    except (OSError, RuntimeError):
        raise Http404 from None
    response = FileResponse(
        stream,
        as_attachment=True,
        filename="download.bin",
        content_type="application/octet-stream",
    )
    response["Cache-Control"] = "private, no-store"
    response["X-Content-Type-Options"] = "nosniff"
    return response
