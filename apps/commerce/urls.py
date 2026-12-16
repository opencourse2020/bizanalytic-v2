from django.urls import path

from . import views

app_name = "commerce"
urlpatterns = [
    path("workspace/<int:ws>/commercial/allowance/", views.allowance, name="allowance"),
    path(
        "workspace/<int:ws>/commercial/<int:analysis>/delivery/<slug:kind>/",
        views.delivery_status,
        name="delivery",
    ),
    path("sandbox/stripe/webhook/", views.webhook, name="webhook"),
    path("workspace/<int:ws>/commercial/<int:analysis>/", views.offer, name="offer"),
    path("workspace/<int:ws>/commercial/orders/<uuid:pk>/", views.status, name="status"),
] + [
    path(
        "workspace/<int:ws>/commercial/<int:analysis>/" + op + "/",
        views.action,
        {"operation": op},
        name=op,
    )
    for op in ("checkout", "diagnostic", "fulfill")
]
