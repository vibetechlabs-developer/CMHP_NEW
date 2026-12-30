"""Offline settings and middleware checks. No Django application or database startup."""
import importlib
import os
from pathlib import Path
import secrets
import sys
from unittest.mock import patch

import environ
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.http import HttpResponse
from django.middleware.security import SecurityMiddleware
from django.test import RequestFactory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
synthetic = dict(DJANGO_ALLOWED_HOSTS="qa.invalid", DJANGO_SECRET_KEY=secrets.token_hex(48),
                 DB_HOST="invalid.invalid", DB_NAME="unused", DB_USER="unused", DB_PASSWORD=secrets.token_hex())
if not __debug__:
    raise RuntimeError("Assertions must be enabled")
with patch.dict(os.environ, synthetic, clear=True), patch.object(environ.Env, "read_env"):
    module = importlib.import_module("config.settings.production")
    settings.configure(**{name: getattr(module, name) for name in dir(module)
                          if name.isupper() and name != "DATABASES"}, DATABASES={})
    assert not settings.DEBUG and not settings.CORS_ALLOW_ALL_ORIGINS
    assert not settings.CORS_ALLOWED_ORIGINS and not settings.CSRF_TRUSTED_ORIGINS
    assert settings.CSRF_COOKIE_SECURE and settings.SESSION_COOKIE_SECURE and settings.AUTH_REFRESH_COOKIE_SECURE
    middleware = SecurityMiddleware(lambda request: HttpResponse("ok"))
    factory = RequestFactory(HTTP_HOST="qa.invalid")
    http = middleware(factory.get("/", HTTP_X_FORWARDED_PROTO="https"))
    assert http.status_code == 301 and http["Location"] == "https://qa.invalid/"
    https = middleware(factory.get("/", secure=True))
    assert https["Strict-Transport-Security"] == "max-age=3600"
    assert https["X-Content-Type-Options"] == "nosniff"
    assert https["Referrer-Policy"] == "same-origin" and settings.X_FRAME_OPTIONS == "DENY"
    for key, value in (("DJANGO_SECURE_SSL_REDIRECT", "false"), ("DJANGO_SESSION_COOKIE_SECURE", "false"),
                       ("DJANGO_CSRF_COOKIE_SECURE", "false"), ("DJANGO_AUTH_REFRESH_COOKIE_SECURE", "false"),
                       ("DJANGO_SECURE_HSTS_SECONDS", "0"), ("DJANGO_ALLOWED_HOSTS", "*"),
                       ("DJANGO_CSRF_TRUSTED_ORIGINS", "http://qa.invalid"),
                       ("DJANGO_CORS_ALLOWED_ORIGINS", "https://*.invalid")):
        with patch.dict(os.environ, {key: value}):
            try:
                importlib.reload(importlib.import_module("config.settings.base"))
                importlib.reload(module)
            except ImproperlyConfigured:
                continue
            raise AssertionError(key)
    print("PASS offline HTTPS redirect, headers, cookies, origin defaults and 8 unsafe overrides")
