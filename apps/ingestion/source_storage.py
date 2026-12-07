from hashlib import sha256
from pathlib import Path

from django.core.files.base import ContentFile
from django.core.files.storage import storages

from .parsing import IntakeError, read_bounded


def key(source):
    return f"{source.dataset.workspace_id}/{source.storage_id.hex}"


def write_source(source, data):
    storage = storages["default"]
    path = key(source)
    resolved_root = Path(storage.location).resolve()
    target = resolved_root / path
    if target.resolve() != target or storage.exists(path):
        raise IntakeError("source_unavailable")
    actual = storage.save(path, ContentFile(data))
    if actual != path:
        storage.delete(actual)
        raise IntakeError("source_unavailable")


def read_source(source):
    storage = storages["default"]
    root = Path(storage.location).resolve()
    path = root / key(source)
    try:
        if path.resolve(strict=True) != path or not path.is_file():
            raise IntakeError("source_unavailable")
        with path.open("rb") as stream:
            data = read_bounded(stream)
    except (OSError, RuntimeError):
        raise IntakeError("source_unavailable") from None
    if len(data) != source.bytes_count or sha256(data).hexdigest() != source.sha256:
        raise IntakeError("source_unavailable")
    return data


def remove_reserved_file(source, *, apply):
    """Only the reservation's workspace key may be removed."""
    storage = storages["default"]
    root = Path(storage.location).resolve()
    path = root / key(source)
    if path.resolve() != path or (path.exists() and not path.is_file()):
        return False
    if apply and path.exists():
        storage.delete(key(source))
    return True
