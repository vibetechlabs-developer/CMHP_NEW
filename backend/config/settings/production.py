"""Production settings.

Used explicitly by wsgi.py/asgi.py. DEBUG is hardcoded off (never taken from
the environment) so a missing/misconfigured variable can never re-enable it.
ALLOWED_HOSTS has no hardcoded fallback - deployment must set it explicitly.
"""
from django.core.exceptions import ImproperlyConfigured
from config.settings.base import *  # noqa: F401,F403
from config.settings.base import BASE_DIR, env

DEBUG = False

ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS")

# CSRF trusted origins default to empty - a deployment that serves a
# browser frontend from another origin must set DJANGO_CSRF_TRUSTED_ORIGINS
# explicitly rather than defaulting to a wildcard/permissive value.
# CORS_ALLOWED_ORIGINS (DJANGO_CORS_ALLOWED_ORIGINS) is read in base.py and
# applies here unchanged.
CSRF_TRUSTED_ORIGINS = env.list("DJANGO_CSRF_TRUSTED_ORIGINS", default=[])

STATIC_ROOT = BASE_DIR / "staticfiles"

# Enable only behind a trusted proxy that strips client-supplied forwarding headers.
if env.bool("DJANGO_TRUST_PROXY_HTTPS", default=False):
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = env.bool("DJANGO_SECURE_SSL_REDIRECT", default=True)
SESSION_COOKIE_SECURE = env.bool("DJANGO_SESSION_COOKIE_SECURE", default=True)
CSRF_COOKIE_SECURE = env.bool("DJANGO_CSRF_COOKIE_SECURE", default=True)
SECURE_HSTS_SECONDS = env.int("DJANGO_SECURE_HSTS_SECONDS", default=3600)

# The refresh-token cookie must never travel over plain HTTP in production when SSL is active.
AUTH_REFRESH_COOKIE_SECURE = env.bool("DJANGO_AUTH_REFRESH_COOKIE_SECURE", default=True)

SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"
X_FRAME_OPTIONS = "DENY"
CORS_ALLOW_ALL_ORIGINS = False

if not all((SECURE_SSL_REDIRECT, SESSION_COOKIE_SECURE, CSRF_COOKIE_SECURE,
            AUTH_REFRESH_COOKIE_SECURE)) or SECURE_HSTS_SECONDS < 1:
    raise ImproperlyConfigured("Production requires HTTPS, secure cookies and HSTS.")
if not ALLOWED_HOSTS or "*" in ALLOWED_HOSTS:
    raise ImproperlyConfigured("Set explicit production hosts.")
if any(not origin.startswith("https://") or "*" in origin
       for origin in [*CSRF_TRUSTED_ORIGINS, *CORS_ALLOWED_ORIGINS]):
    raise ImproperlyConfigured("Use explicit HTTPS origins in production.")
