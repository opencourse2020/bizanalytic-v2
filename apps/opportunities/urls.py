from django.urls import path

from . import views

app_name = "opportunities"
urlpatterns = [
    path("", views.history, name="history"),
    path("analysis/<int:analysis>/", views.start, name="start"),
    path("runs/<int:pk>/", views.detail, name="detail"),
    path("runs/<int:pk>/<slug:finding>/", views.finding, name="finding"),
    path("runs/<int:pk>/<slug:finding>/review/", views.review, name="review"),
]
