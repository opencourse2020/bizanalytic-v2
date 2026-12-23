from django.conf import settings
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("", include("apps.commerce.urls")),
    path("admin/", admin.site.urls),
    path("workspace/<int:workspace_id>/reports/", include("apps.reports.urls")),
    path("workspace/<int:workspace_id>/interpretations/", include("apps.interpretation.urls")),
    path("account/", include("apps.accounts.urls")),
    path("workspace/<int:workspace_id>/opportunities/", include("apps.opportunities.urls")),
    path("workspace/<int:workspace_id>/optimization/", include("apps.optimization.urls")),
    path("workspace/<int:workspace_id>/analytics/", include("apps.analytics.urls")),
    path("workspace/", include("apps.workspaces.urls")),
    path("workspace/<int:workspace_id>/datasets/", include("apps.ingestion.urls")),
    path("", include("apps.core.urls")),
    path("", include("apps.core.public_urls")),
]

if settings.ENVIRONMENT in ("local", "test"):
    urlpatterns.append(path("advisory/", include("apps.advisory.urls")))
