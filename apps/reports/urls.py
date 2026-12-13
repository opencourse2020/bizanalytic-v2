from django.urls import path

from . import views

app_name = "reports"
urlpatterns = [
    path("", views.history, name="history"),
    path("analysis/<int:analysis>/", views.generate, name="generate"),
    path("runs/<int:pk>/", views.detail, name="detail"),
    path("runs/<int:pk>/pdf/", views.download, name="download"),
]
