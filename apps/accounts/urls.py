from django.contrib.auth.views import LogoutView
from django.urls import path
from django.views.generic import TemplateView

from . import views
from .views import customer_required, private_page

app_name = "accounts"


def notice(heading, detail):
    return private_page(
        TemplateView.as_view(
            template_name="p4_accounts/notice.html",
            extra_context={"heading": heading, "detail": detail},
        )
    )


urlpatterns = [
    path("register/", private_page(views.RegisterView.as_view()), name="register"),
    path("login/", private_page(views.LoginView.as_view()), name="login"),
    path("logout/", private_page(LogoutView.as_view()), name="logout"),
    path("verify/resend/", private_page(views.ResendView.as_view()), name="verify_resend"),
    path(
        "verify/confirm/<uuid:confirmation>/",
        private_page(views.VerifyView.as_view()),
        name="verify_confirm",
    ),
    path("verify/<str:token>/", private_page(views.VerifyView.as_view()), name="verify"),
    path(
        "check-email/",
        notice("Check your email", "If the account is eligible, we will send instructions."),
        name="check_email",
    ),
    path("verified/", notice("Email verified", "You may now sign in."), name="verified"),
    path("password/reset/", private_page(views.ResetRequestView.as_view()), name="password_reset"),
    path(
        "password/reset/<uidb64>/<token>/",
        private_page(views.ResetConfirmView.as_view()),
        name="password_reset_confirm",
    ),
    path(
        "password/reset/complete/",
        notice("Password reset", "Sign in using your new password."),
        name="password_reset_complete",
    ),
    path(
        "settings/", private_page(customer_required(views.SettingsView.as_view())), name="settings"
    ),
    path(
        "password/change/",
        private_page(customer_required(views.PasswordChangeView.as_view())),
        name="password_change",
    ),
    path(
        "password/changed/",
        private_page(customer_required(notice("Password changed", "Your new password is active."))),
        name="password_change_done",
    ),
    path("close/", private_page(customer_required(views.ClosureView.as_view())), name="close"),
    path(
        "closed/",
        notice(
            "Closure requested", "Your sign-in is disabled. Records are retained pending review."
        ),
        name="closed",
    ),
]
