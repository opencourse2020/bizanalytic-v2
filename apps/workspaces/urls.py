from django.urls import path

from .views import home

app_name = "workspaces"

urlpatterns = [
    path("", home, name="home"),
    path("<int:workspace_id>/", home, name="detail"),
]
