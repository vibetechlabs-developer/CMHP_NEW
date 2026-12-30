from contextvars import ContextVar
from ipaddress import ip_address

audit_ip = ContextVar("audit_ip", default=None)


class AuditContextMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # REMOTE_ADDR is the peer. Forwarded headers require a trusted proxy policy.
        try:
            peer = str(ip_address(request.META.get("REMOTE_ADDR", "")))
        except ValueError:
            peer = None
        token = audit_ip.set(peer)
        try:
            return self.get_response(request)
        finally:
            audit_ip.reset(token)
