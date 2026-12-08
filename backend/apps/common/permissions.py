from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsActiveSuperuser(BasePermission):
    """Deny by default: only an authenticated, active superuser passes.

    This is a Django-admin-style authorization check only - it says
    nothing about, and never implicitly grants, company business access.
    apps.companies.services.active_companies_for_user() and
    apps.permissions.services.effective_permission_codes() are unaffected
    by is_superuser and must stay that way; a superuser who administers
    users through this permission class still has zero company
    memberships/roles unless one is explicitly assigned, same as anyone
    else.
    """

    message = "You must be an active superuser to perform this action."

    def has_permission(self, request, view):
        return is_active_superuser(request.user)


def is_active_superuser(user):
    """The single rule behind IsActiveSuperuser. The current-user response's
    `capabilities.can_manage_material_catalog` uses this same function, so the UI
    flag can never disagree with the server's write check.
    """
    return bool(user and user.is_authenticated and user.is_active and user.is_superuser)


class PageAccessPermission(BasePermission):
    """Enforce per-user page-level View / Edit access.
    GET / HEAD / OPTIONS require View; all other methods require Edit.
    Superusers always pass.
    """

    def __init__(self, page_key):
        self.page_key = page_key
        self.message = f"You do not have permission to access {page_key}."

    def __call__(self):
        return self

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated and user.is_active):
            return False
        if user.is_superuser:
            return True
        from apps.permissions.services import user_has_page_access

        needs_edit = request.method not in SAFE_METHODS
        return user_has_page_access(user, self.page_key, edit=needs_edit)


class CanManageMaterialsSuppliers(BasePermission):
    """Active superusers OR configured users with Edit access on `materials_suppliers`."""

    message = "You do not have permission to manage materials and suppliers."

    def has_permission(self, request, view):
        user = request.user
        if is_active_superuser(user):
            return True
        if not (user and user.is_authenticated and user.is_active and getattr(user, "page_access_configured", False)):
            return False
        from apps.permissions.services import user_has_page_access

        return user_has_page_access(user, "materials_suppliers", edit=True)


class CanViewMaterialsSuppliers(BasePermission):
    """Active superusers OR configured users with View access on `materials_suppliers` or `purchasing`."""

    message = "You do not have permission to view materials and suppliers."

    def has_permission(self, request, view):
        user = request.user
        if is_active_superuser(user):
            return True
        if not (user and user.is_authenticated and user.is_active and getattr(user, "page_access_configured", False)):
            return False
        from apps.permissions.services import user_has_page_access

        return (
            user_has_page_access(user, "materials_suppliers", edit=False)
            or user_has_page_access(user, "purchasing", edit=False)
            or user_has_page_access(user, "inventory_stock", edit=False)
        )
