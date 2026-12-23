from django.urls import path

from . import views

app_name = "advisory"
urlpatterns = [
    path("inquiry/", views.inquiry, name="inquiry"),
    path("received/", views.received, name="received"),
]
