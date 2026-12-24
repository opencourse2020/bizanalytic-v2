from django.urls import path

from . import guided_views, views

app_name = "optimization"
urlpatterns = [
    path("", views.history, name="history"),
    path("analysis/<int:analysis>/readiness/", views.readiness, name="readiness"),
    path("analysis/<int:analysis>/scenario/", views.create, name="create"),
    path("runs/<int:pk>/guided/", guided_views.guided, name="guided"),
    path("runs/<int:pk>/", views.detail, name="detail"),
]
