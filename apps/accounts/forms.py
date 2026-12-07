from functools import partial

from django import forms
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm
from django.contrib.auth.password_validation import validate_password
from django.db import transaction

from .limits import allow_attempt
from .models import User
from .services import CUSTOMER_FIELDS


class EmailForm(forms.Form):
    email = forms.EmailField(max_length=254)

    def clean_email(self):
        return User.objects.normalize_email(self.cleaned_data["email"])


class RegistrationForm(EmailForm):
    password1 = forms.CharField(label="Password", strip=False, widget=forms.PasswordInput)
    password2 = forms.CharField(label="Confirm password", strip=False, widget=forms.PasswordInput)

    def clean(self):
        data = super().clean()
        password = data.get("password1")
        confirmation = data.get("password2")
        if password and confirmation and password != confirmation:
            self.add_error("password2", "The passwords do not match.")
        if password and "email" in data:
            try:
                validate_password(password, user=User(email=data["email"]))
            except forms.ValidationError as exc:
                self.add_error("password1", exc)
        return data


class CustomerAuthenticationForm(AuthenticationForm):
    username = forms.EmailField(label="Email", max_length=254)

    def clean(self):
        email = self.cleaned_data.get("username")
        if email and self.cleaned_data.get("password"):
            email = User.objects.normalize_email(email)
            self.cleaned_data["username"] = email
            if not allow_attempt("login-address", email, 15):
                raise self.get_invalid_login_error()
        return super().clean()

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.verified_at or user.closure_requested_at or user.is_staff or user.is_superuser:
            raise self.get_invalid_login_error()


class CustomerResetForm(PasswordResetForm):
    def clean_email(self):
        return User.objects.normalize_email(self.cleaned_data["email"])

    def get_users(self, email):
        if not allow_attempt("recovery-address", email, 3):
            return
        for user in User.objects.filter(email=email, verified_at__isnull=False, **CUSTOMER_FIELDS):
            if user.has_usable_password():
                yield user

    def send_mail(self, *args, **kwargs):
        transaction.on_commit(partial(super().send_mail, *args, **kwargs), robust=True)


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name")


class PasswordConfirmationForm(forms.Form):
    password = forms.CharField(strip=False, widget=forms.PasswordInput)
