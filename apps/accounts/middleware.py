from django.contrib.auth.views import PasswordResetConfirmView
from django.utils.cache import add_never_cache_headers


def protect_identity_links(get_response):
    """Cover token responses even when a redirect or CSRF rejection precedes the view."""

    def middleware(request):
        response = get_response(request)
        match = request.resolver_match
        if match is None:
            sensitive = request.path_info.startswith(
                ("/account/verify/", "/account/password/reset/")
            )
        else:
            sensitive = match.view_name == "accounts:verify" or (
                match.view_name == "accounts:password_reset_confirm"
                and match.kwargs.get("token") != PasswordResetConfirmView.reset_url_token
            )
        if sensitive:
            response["Referrer-Policy"] = "no-referrer"
            add_never_cache_headers(response)
        return response

    return middleware
