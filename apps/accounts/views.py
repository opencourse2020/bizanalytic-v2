from functools import wraps
from urllib.parse import urlsplit
from uuid import uuid4

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth import views as auth
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import Http404, HttpResponseRedirect
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.views.generic import FormView, TemplateView

from . import forms, services
from .models import User


def private_page(view):
    @sensitive_post_parameters()
    @never_cache
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        response = view(request, *args, **kwargs)
        response.setdefault("Referrer-Policy", "same-origin")
        return response

    return wrapped


def customer_required(view):
    @login_required
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        user = request.user
        if not User.objects.filter(
            pk=user.pk, verified_at__isnull=False, **services.CUSTOMER_FIELDS
        ).exists():
            raise Http404
        return view(request, *args, **kwargs)

    return wrapped


class IdentityFormView(FormView):
    template_name = "p4_accounts/form.html"
    success_url = reverse_lazy("accounts:check_email")


class RegisterView(IdentityFormView):
    form_class = forms.RegistrationForm
    extra_context = {"heading": "Create account"}

    def form_valid(self, form):
        services.register(form.cleaned_data["email"], form.cleaned_data["password1"])
        return super().form_valid(form)


class ResendView(IdentityFormView):
    form_class = forms.EmailForm
    extra_context = {"heading": "Resend verification"}

    def form_valid(self, form):
        services.resend(form.cleaned_data["email"])
        return super().form_valid(form)


class VerifyView(TemplateView):
    template_name = "p4_accounts/verify.html"
    extra_context = {"heading": "Verify your email"}

    def get_context_data(self, **kwargs):
        kwargs.pop("token", None)
        return {"form": forms.PasswordConfirmationForm(), **super().get_context_data(**kwargs)}

    def get(self, request, token=None, confirmation=None):
        if token is not None:
            # The emailed URL hands off to a clean URL before loading any resources.
            if services.verification_claims(token) is None:
                response = render(
                    request,
                    "p4_accounts/notice.html",
                    {
                        "heading": "Verification link unavailable",
                        "detail": "Request a new email verification link to continue.",
                    },
                )
            else:
                handle = uuid4()
                request.session["verification_link"] = [str(handle), token]
                response = redirect("accounts:verify_confirm", confirmation=handle)
            return response
        return super().get(request)

    def post(self, request, token=None, confirmation=None):
        if token is None:
            handle, candidate = request.session.get("verification_link", (None, ""))
            token = candidate if str(confirmation) == handle else ""

        form = forms.PasswordConfirmationForm(request.POST)
        if form.is_valid() and services.verify(token, form.cleaned_data["password"]):
            request.session.pop("verification_link", None)
            return redirect("accounts:verified")
        return self.render_to_response(self.get_context_data(invalid=True), status=400)


class LoginView(auth.LoginView):
    template_name = "p4_accounts/login.html"
    authentication_form = forms.CustomerAuthenticationForm
    extra_context = {"heading": "Sign in"}


class ResetRequestView(auth.PasswordResetView):
    template_name = "p4_accounts/form.html"
    form_class = forms.CustomerResetForm
    success_url = reverse_lazy("accounts:check_email")
    email_template_name = "p4_accounts/reset_email.txt"
    subject_template_name = "p4_accounts/reset_subject.txt"
    extra_context = {"heading": "Reset your password"}

    def form_valid(self, form):
        origin = urlsplit(settings.IDENTITY_ORIGIN)
        form.save(
            domain_override=origin.netloc,
            use_https=origin.scheme == "https",
            token_generator=self.token_generator,
            email_template_name=self.email_template_name,
            subject_template_name=self.subject_template_name,
        )
        return HttpResponseRedirect(self.get_success_url())


class ResetConfirmView(auth.PasswordResetConfirmView):
    template_name = "p4_accounts/reset_confirm.html"
    success_url = reverse_lazy("accounts:password_reset_complete")
    extra_context = {"heading": "Choose a new password"}

    def dispatch(self, request, *args, **kwargs):
        if request.method == "POST":
            with transaction.atomic():
                return super().dispatch(request, *args, **kwargs)
        return super().dispatch(request, *args, **kwargs)

    def get_user(self, uidb64):
        candidate = super().get_user(uidb64)
        if candidate is None:
            return None
        users = User.objects.filter(
            pk=candidate.pk, verified_at__isnull=False, **services.CUSTOMER_FIELDS
        )
        if self.request.method == "POST":
            users = users.select_for_update()
        return users.first()

    def form_valid(self, form):
        response = super().form_valid(form)
        services.schedule_email(
            "Your BizAnalytic password was reset",
            "If you did not reset your password, contact support.",
            self.user.email,
        )
        return response


class SettingsView(IdentityFormView):
    form_class = forms.ProfileForm
    template_name = "p4_accounts/settings.html"
    extra_context = {"heading": "Account settings"}
    success_url = reverse_lazy("accounts:settings")

    def get_form_kwargs(self):
        return {**super().get_form_kwargs(), "instance": self.request.user}

    def form_valid(self, form):
        self.request.user.first_name = form.cleaned_data["first_name"]
        self.request.user.last_name = form.cleaned_data["last_name"]
        self.request.user.save(update_fields=["first_name", "last_name"])
        messages.success(self.request, "Profile saved.")
        return super().form_valid(form)


class PasswordChangeView(auth.PasswordChangeView):
    template_name = "p4_accounts/form.html"
    success_url = reverse_lazy("accounts:password_change_done")
    extra_context = {"heading": "Change your password"}

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        user = (
            User.objects.select_for_update()
            .filter(pk=request.user.pk, verified_at__isnull=False, **services.CUSTOMER_FIELDS)
            .first()
        )
        if user is None:
            raise Http404
        request.user = user
        return super().post(request, *args, **kwargs)

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Password changed.")
        services.schedule_email(
            "Your BizAnalytic password was changed",
            "If you did not change your password, contact support.",
            self.request.user.email,
        )
        return response


class ClosureView(IdentityFormView):
    form_class = forms.PasswordConfirmationForm
    extra_context = {"heading": "Request account closure"}
    success_url = reverse_lazy("accounts:closed")

    def form_valid(self, form):
        if not services.request_closure(self.request.user.pk, form.cleaned_data["password"]):
            form.add_error("password", "Enter your current password.")
            return self.form_invalid(form)
        logout(self.request)
        return super().form_valid(form)
