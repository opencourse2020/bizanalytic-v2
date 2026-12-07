from django.urls import path

from . import views

app_name = "analytics"
urlpatterns = [
    path("", views.history, name="history"),
    path("datasets/<int:dataset_id>/<int:number>/", views.start, name="start"),
    path("runs/<int:run_id>/", views.detail, name="detail"),
]
