from django.conf import settings
from django.http import Http404

from .models import Workspace


def private_tools_available():
    return settings.ENVIRONMENT in ("local", "test")


def owned_workspaces(user):
    if not user.is_authenticated:
        return Workspace.objects.none()
    return Workspace.objects.filter(
        owner_id=user.pk,
        owner__is_active=True,
        owner__verified_at__isnull=False,
        owner__closure_requested_at__isnull=True,
        owner__is_staff=False,
        owner__is_superuser=False,
        status=Workspace.Status.ACTIVE,
    )


def require_workspace(user, workspace_id=None):
    queryset = owned_workspaces(user)
    if workspace_id is not None:
        queryset = queryset.filter(pk=workspace_id)
    workspace = queryset.first()
    if workspace is None:
        raise Http404
    return workspace


def require_owned_object(user, queryset, *, workspace_id, object_id):
    """For models with a direct, mandatory workspace foreign key."""
    if type(workspace_id) is not int or workspace_id < 1:
        raise Http404
    authorized = owned_workspaces(user).filter(pk=workspace_id)
    obj = queryset.filter(workspace__in=authorized, pk=object_id).first()
    if obj is None:
        raise Http404
    return obj
