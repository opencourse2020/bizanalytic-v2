from django.urls import path

from . import views

app_name = "interpretation"
urlpatterns = [
    path("", views.history, name="history"),
    path("analysis/<int:analysis>/", views.start, name="start"),
    path("runs/<int:pk>/", views.detail, name="detail"),
]
