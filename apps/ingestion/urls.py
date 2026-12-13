from django.urls import path

from . import views

app_name = "ingestion"
version_path = "<int:dataset_id>/versions/<int:number>/"
urlpatterns = [
    path("", views.history, name="history"),
    path("upload/", views.upload, name="upload"),
    path("<int:dataset_id>/", views.dataset_detail, name="dataset"),
    path("<int:dataset_id>/upload/", views.upload, name="replace"),
    path(version_path, views.version_detail, name="version"),
    path(version_path + "worksheet/", views.worksheet, name="worksheet"),
    path(version_path + "mapping/", views.mapping, name="mapping"),
    path(version_path + "source/", views.source_file, name="source"),
    path(version_path + "finalize/", views.finalize, name="finalize"),
    path(version_path + "retry/", views.retry, name="retry"),
    path(version_path + "reprocess/", views.reprocess, name="reprocess"),
]
