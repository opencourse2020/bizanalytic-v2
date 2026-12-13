from django.urls import path

from . import public, views

app_name = "core"
urlpatterns = [
    path("", public.page, {"template": "home"}, name="home"),
    path("robots.txt", public.robots, name="robots"),
    path("sitemap.xml", public.sitemap, name="sitemap"),
    path("health/live/", views.live, name="live"),
]
