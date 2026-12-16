from django.core.files.uploadhandler import FileUploadHandler, StopUpload
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.urls import reverse

from .parsing import limit


class LimitUpload(FileUploadHandler):
    def __init__(self, request):
        super().__init__(request)
        self.bytes_seen = 0
        self.files_seen = 0

    def new_file(self, *args, **kwargs):
        super().new_file(*args, **kwargs)
        self.files_seen += 1
        if self.files_seen > 1:
            self._stop()

    def receive_data_chunk(self, raw_data, start):
        self.bytes_seen += len(raw_data)
        if self.bytes_seen > limit("bytes"):
            self._stop()
        return raw_data

    def file_complete(self, file_size):
        return None

    def _stop(self):
        self.request.ingestion_limit_reached = True
        raise StopUpload(connection_reset=True)


def oversized_upload(recovery_url):
    # Render without request context processors, including on early middleware rejection.
    return HttpResponse(
        render_to_string("p5a_ingestion/upload_too_large.html", {"recovery_url": recovery_url}),
        status=413,
    )


class IngestionUploadMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_view(self, request, view_func, view_args, view_kwargs):
        if request.method != "POST" or request.resolver_match.view_name not in (
            "ingestion:upload",
            "ingestion:replace",
        ):
            return None
        try:
            length = int(request.META.get("CONTENT_LENGTH", 0) or 0)
        except ValueError:
            return HttpResponse("Invalid request size.", status=400)
        if length > limit("bytes") + 65536:
            return oversized_upload(reverse("workspaces:home"))
        request.upload_handlers.insert(0, LimitUpload(request))
        return None
