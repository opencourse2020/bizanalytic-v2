from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import AdminUserCreationForm, UserChangeForm
from django.db import transaction

from .models import User


class AddUserForm(AdminUserCreationForm):
    class Meta(AdminUserCreationForm.Meta):
        model = User
        fields = ("email",)


class EditUserForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = User


@admin.register(User)
class AccountAdmin(UserAdmin):
    add_form = AddUserForm
    form = EditUserForm
    ordering = ("email",)
    list_display = ("email", "is_active", "verified_at", "is_staff")
    list_filter = ("is_active", "is_staff", "verified_at", "closure_requested_at")
    search_fields = ("email",)
    add_fieldsets = ((None, {"fields": ("email", "usable_password", "password1", "password2")}),)
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (
            "Access",
            {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")},
        ),
        ("Dates", {"fields": ("last_login", "date_joined", "verified_at", "closure_requested_at")}),
    )

    def get_readonly_fields(self, request, obj=None):
        fields = ("verified_at", "closure_requested_at")
        if obj is not None:
            fields += ("email",)
            if obj.closure_requested_at:
                fields += ("is_active",)
        return fields

    def has_add_permission(self, request):
        return request.user.is_superuser and super().has_add_permission(request)

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser and super().has_change_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        return False

    @transaction.atomic
    def save_model(self, request, obj, form, change):
        if not change:
            super().save_model(request, obj, form, change)
            return
        current = User.objects.select_for_update().get(pk=obj.pk)
        fields = {"is_active", "is_staff", "is_superuser"}.intersection(form.changed_data)
        if current.closure_requested_at:
            fields.discard("is_active")
        for field in fields:
            setattr(current, field, getattr(obj, field))
        if fields:
            current.save(update_fields=fields)
