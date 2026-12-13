"""Fallback-link test fixture before public routes are mounted."""

from django.urls import include, path

urlpatterns = [path("", include("apps.core.urls")), path("account/", include("apps.accounts.urls"))]
