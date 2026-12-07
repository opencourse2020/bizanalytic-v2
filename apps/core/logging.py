import logging
import time

from django.conf import settings


class SafeFormatter(logging.Formatter):
    """Allow only operational metadata. Request paths and messages may contain secrets."""

    converter = time.gmtime

    def format(self, record):
        error = record.exc_info[0].__name__ if record.exc_info and record.exc_info[0] else "-"
        status = getattr(record, "status_code", None)
        return (
            f"{self.formatTime(record, '%Y-%m-%dT%H:%M:%SZ')} {settings.ENVIRONMENT} "
            f"{record.levelname} {record.name} {record.module}:{record.lineno} "
            f"status={status if isinstance(status, int) else '-'} error={error}"
        )
