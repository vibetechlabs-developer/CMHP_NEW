from django.core.exceptions import ValidationError
from django.db import transaction

from apps.audit.services import record
from apps.companies.models import CompanyMembership
from apps.permissions.models import (
    CompanyRole,
    MembershipRole,
    PermissionDefinition,
    StoreRole,
    StoreRoleAssignment,
    UserPageAccess,
    normalize_permission_code,
)
from apps.permissions.page_registry import (
    ALL_PAGE_KEYS,
    INVENTORY_PAGE_KEYS,
    PAGE_MAP,
    ROLE_LABELS,
    get_role_defaults,
)
from apps.stores.models import SharedStore, StoreMembership

ROLE_TRACKED_FIELDS = ["name", "description"]


def _role_snapshot(role):
    return {field: getattr(role, field) for field in ROLE_TRACKED_FIELDS}


def _page_access_granted_codes(user):
    """Return all permission codes granted to `user` via their UserPageAccess rows."""
    entries = UserPageAccess.objects.filter(user=user).filter(
        can_view=True
    ) | UserPageAccess.objects.filter(user=user, can_edit=True)
    granted = set()
    for entry in entries.distinct():
        page = PAGE_MAP.get(entry.page_key)
        if not page:
            continue
        if entry.can_edit:
            granted.update(page["view_codes"])
            granted.update(page["edit_codes"])
        elif entry.can_view:
            granted.update(page["view_codes"])
    return granted


def user_has_page_access(user, page_key, *, edit=False):
    """Return True if `user` has View (or Edit when `edit=True`) access on `page_key`."""
    if user is None or not getattr(user, "is_authenticated", False):
        return False
    if not user.is_active:
        return False
    if user.is_superuser:
        return True
    if page_key not in PAGE_MAP:
        return False
    row = (
        UserPageAccess.objects.filter(user=user, page_key=page_key)
        .values("can_view", "can_edit")
        .first()
    )
    if row is None:
        return False
    if edit:
        return bool(row["can_edit"])
    return bool(row["can_view"] or row["can_edit"])


def get_user_page_access_map(user):
    """Return `{page_key: 'none'|'view'|'edit'}` for every registered page."""
    if getattr(user, "is_superuser", False):
        return {page_key: "edit" for page_key in ALL_PAGE_KEYS}
    rows = {
        row["page_key"]: row
        for row in UserPageAccess.objects.filter(user=user).values("page_key", "can_view", "can_edit")
    }
    result = {}
    for page_key in ALL_PAGE_KEYS:
        row = rows.get(page_key)
        if row and row["can_edit"]:
            result[page_key] = "edit"
        elif row and row["can_view"]:
            result[page_key] = "view"
        else:
            result[page_key] = "none"
    return result


def get_me_page_access_payload(user):
    """Payload for GET /api/v1/me/page-access/."""
    is_super = bool(getattr(user, "is_superuser", False))
    full_map = get_user_page_access_map(user)
    pages = {k: v for k, v in full_map.items() if v in ("view", "edit")}
    role_code = "ADMIN" if is_super else (getattr(user, "role", "") or "")
    has_inventory = is_super or any(k in pages for k in INVENTORY_PAGE_KEYS)
    return {
        "is_superuser": is_super,
        "role": role_code,
        "role_label": ROLE_LABELS.get(role_code, role_code or "User"),
        "pages": pages,
        "has_inventory_access": has_inventory,
    }


@transaction.atomic
def seed_user_page_access(user, role_code=None, actor=None, *, sync_store=True):
    """Seed UserPageAccess entries for `user` from the role's default matrix."""
    effective_role = role_code if role_code is not None else getattr(user, "role", "")
    defaults = get_role_defaults(effective_role)
    for page_key, level in defaults.items():
        UserPageAccess.objects.update_or_create(
            user=user,
            page_key=page_key,
            defaults={
                "can_view": level in ("view", "edit"),
                "can_edit": level == "edit",
                "updated_by": actor,
            },
        )
    has_inv = bool(getattr(user, "is_superuser", False)) or any(
        defaults.get(k) in ("view", "edit") for k in INVENTORY_PAGE_KEYS
    )
    user.page_access_configured = True
    if sync_store:
        user.common_inventory_access = has_inv
        user.save(update_fields=["page_access_configured", "common_inventory_access", "updated_at"])
        if has_inv:
            active_stores = list(SharedStore.objects.filter(is_active=True).order_by("id"))
            if len(active_stores) == 1 and not StoreMembership.objects.filter(
                user=user, is_active=True
            ).exists():
                from apps.stores.services import assign_store_membership

                assign_store_membership(actor=actor or user, user=user, store=active_stores[0])
        else:
            from apps.stores.services import deactivate_store_membership

            for sm in StoreMembership.objects.filter(user=user, is_active=True).select_related("store"):
                deactivate_store_membership(actor=actor or user, membership=sm)
    else:
        user.save(update_fields=["page_access_configured", "updated_at"])
    return defaults


@transaction.atomic
def update_user_page_access(*, actor, target_user, pages_dict, store_id=None):
    """Validate and update `target_user`'s page access, audit before -> after, and sync store membership."""
    if not isinstance(pages_dict, dict):
        raise ValidationError({"pages": "pages must be an object mapping page_key to 'none'|'view'|'edit'."})

    unknown_keys = sorted(set(pages_dict.keys()) - set(ALL_PAGE_KEYS))
    if unknown_keys:
        raise ValidationError({"pages": f"Unknown page key(s): {', '.join(unknown_keys)}"})

    valid_levels = {"none", "view", "edit"}
    invalid_values = {
        k: v for k, v in pages_dict.items() if not isinstance(v, str) or v not in valid_levels
    }
    if invalid_values:
        raise ValidationError(
            {"pages": f"Invalid access level(s): {invalid_values}. Must be 'none', 'view', or 'edit'."}
        )

    before = get_user_page_access_map(target_user)
    next_map = dict(before)
    next_map.update(pages_dict)

    has_inventory = any(next_map.get(k) in ("view", "edit") for k in INVENTORY_PAGE_KEYS)
    active_stores = list(SharedStore.objects.filter(is_active=True).order_by("code", "id"))
    active_memberships = list(
        StoreMembership.objects.filter(
            user=target_user, is_active=True, store__is_active=True
        ).select_related("store")
    )

    from apps.stores.services import assign_store_membership, deactivate_store_membership

    if has_inventory:
        if store_id is not None:
            store = SharedStore.objects.filter(pk=store_id, is_active=True).first()
            if store is None:
                raise ValidationError({"store_id": "Selected shared store was not found or is inactive."})
            assign_store_membership(actor=actor, user=target_user, store=store)
        elif not active_memberships:
            if len(active_stores) == 1:
                assign_store_membership(actor=actor, user=target_user, store=active_stores[0])
            elif len(active_stores) > 1:
                raise ValidationError(
                    {"store_id": "Select a shared store for Common Inventory access."}
                )
    else:
        for sm in StoreMembership.objects.filter(user=target_user, is_active=True).select_related("store"):
            deactivate_store_membership(actor=actor, membership=sm)

    if not getattr(target_user, "is_superuser", False):
        for page_key in ALL_PAGE_KEYS:
            level = next_map.get(page_key, "none")
            UserPageAccess.objects.update_or_create(
                user=target_user,
                page_key=page_key,
                defaults={
                    "can_view": level in ("view", "edit"),
                    "can_edit": level == "edit",
                    "updated_by": actor,
                },
            )

    target_user.page_access_configured = True
    target_user.common_inventory_access = bool(getattr(target_user, "is_superuser", False) or has_inventory)
    target_user.save(update_fields=["page_access_configured", "common_inventory_access", "updated_at"])

    after = get_user_page_access_map(target_user)
    if before != after:
        record(
            actor=actor,
            action="user.page_access_updated",
            target_type="user",
            target_id=target_user.id,
            before=before,
            after=after,
        )
    return after


def effective_permission_codes(user, company):
    """The set of COMPANY-scope permission codes `user` currently holds within `company`.

    Deny by default: requires active user, active company, and active
    CompanyMembership. Superusers with membership receive all active COMPANY
    permission codes. Users with `page_access_configured=True` receive the
    codes granted by their UserPageAccess ticks. Legacy unconfigured test
    users fall back to active CompanyRole assignments.
    """
    if user is None or not getattr(user, "is_authenticated", False):
        return frozenset()
    if not user.is_active:
        return frozenset()
    if company is None or not company.is_active:
        return frozenset()

    if user.is_superuser:
        has_membership = CompanyMembership.objects.filter(
            user=user, company=company, is_active=True
        ).exists()
        if not has_membership:
            return frozenset()
        return frozenset(
            PermissionDefinition.objects.filter(
                is_active=True,
                scope=PermissionDefinition.Scope.COMPANY,
            ).values_list("code", flat=True)
        )

    if getattr(user, "page_access_configured", False):
        has_membership = CompanyMembership.objects.filter(
            user=user, company=company, is_active=True
        ).exists()
        if not has_membership:
            return frozenset()
        granted = _page_access_granted_codes(user)
        if not granted:
            return frozenset()
        return frozenset(
            PermissionDefinition.objects.filter(
                is_active=True,
                scope=PermissionDefinition.Scope.COMPANY,
                code__in=granted,
            ).values_list("code", flat=True)
        )

    codes = (
        PermissionDefinition.objects.filter(
            is_active=True,
            scope=PermissionDefinition.Scope.COMPANY,
            company_roles__is_active=True,
            company_roles__company=company,
            company_roles__membership_assignments__is_active=True,
            company_roles__membership_assignments__membership__is_active=True,
            company_roles__membership_assignments__membership__user=user,
            company_roles__membership_assignments__membership__company=company,
        )
        .values_list("code", flat=True)
        .distinct()
    )
    return frozenset(codes)


def user_has_permission(user, company, permission_code):
    """Whether `user` currently holds `permission_code` within `company`."""
    return normalize_permission_code(permission_code) in effective_permission_codes(user, company)


def effective_store_permission_codes(user, store):
    """The set of STORE-scope permission codes `user` currently holds within `store`."""
    if user is None or not getattr(user, "is_authenticated", False):
        return frozenset()
    if not user.is_active:
        return frozenset()
    if store is None or not store.is_active:
        return frozenset()

    if user.is_superuser:
        has_membership = StoreMembership.objects.filter(
            user=user, store=store, is_active=True
        ).exists()
        if not has_membership:
            return frozenset()
        return frozenset(
            PermissionDefinition.objects.filter(
                is_active=True,
                scope=PermissionDefinition.Scope.STORE,
            ).values_list("code", flat=True)
        )

    if getattr(user, "page_access_configured", False):
        has_membership = StoreMembership.objects.filter(
            user=user, store=store, is_active=True
        ).exists()
        if not has_membership:
            return frozenset()
        granted = _page_access_granted_codes(user)
        if not granted:
            return frozenset()
        return frozenset(
            PermissionDefinition.objects.filter(
                is_active=True,
                scope=PermissionDefinition.Scope.STORE,
                code__in=granted,
            ).values_list("code", flat=True)
        )

    codes = (
        PermissionDefinition.objects.filter(
            is_active=True,
            scope=PermissionDefinition.Scope.STORE,
            store_roles__is_active=True,
            store_roles__store=store,
            store_roles__membership_assignments__is_active=True,
            store_roles__membership_assignments__membership__is_active=True,
            store_roles__membership_assignments__membership__user=user,
            store_roles__membership_assignments__membership__store=store,
        )
        .values_list("code", flat=True)
        .distinct()
    )
    return frozenset(codes)


def store_user_has_permission(user, store, permission_code):
    """Whether `user` currently holds `permission_code` within `store`."""
    return normalize_permission_code(permission_code) in effective_store_permission_codes(user, store)


def user_has_permission_in_any_store(user, permission_code):
    """Whether `user` holds `permission_code` in at least one active store they belong to."""
    if user is None or not getattr(user, "is_authenticated", False):
        return False
    if not user.is_active:
        return False

    normalized = normalize_permission_code(permission_code)

    if user.is_superuser:
        return PermissionDefinition.objects.filter(
            code=normalized,
            is_active=True,
            scope=PermissionDefinition.Scope.STORE,
        ).exists()

    if getattr(user, "page_access_configured", False):
        has_any_store = StoreMembership.objects.filter(
            user=user, is_active=True, store__is_active=True
        ).exists()
        if not has_any_store:
            return False
        granted = _page_access_granted_codes(user)
        if normalized not in granted:
            return False
        return PermissionDefinition.objects.filter(
            code=normalized,
            is_active=True,
            scope=PermissionDefinition.Scope.STORE,
        ).exists()

    return PermissionDefinition.objects.filter(
        code=normalized,
        is_active=True,
        scope=PermissionDefinition.Scope.STORE,
        store_roles__is_active=True,
        store_roles__store__is_active=True,
        store_roles__membership_assignments__is_active=True,
        store_roles__membership_assignments__membership__is_active=True,
        store_roles__membership_assignments__membership__user=user,
    ).exists()


@transaction.atomic
def assign_role(membership, role):
    """Assign `role` to `membership`, idempotently.

    Requires both to belong to the same company - raises ValidationError
    otherwise, independent of whatever validation the model/admin layer
    also does. Reactivates an existing inactive assignment instead of
    creating a duplicate row (the (membership, role) unique constraint
    covers inactive rows too, so a duplicate insert would fail anyway;
    this is what makes repeated calls idempotent instead of erroring).
    `select_for_update()` avoids a race between two concurrent callers
    both seeing "does not exist yet" and both trying to insert.
    """
    if membership.company_id != role.company_id:
        raise ValidationError("Role and membership must belong to the same company.")

    assignment, created = MembershipRole.objects.select_for_update().get_or_create(
        membership=membership, role=role
    )
    if not created and not assignment.is_active:
        assignment.is_active = True
        assignment.save(update_fields=["is_active", "updated_at"])
    return assignment


@transaction.atomic
def deactivate_role_assignment(membership, role):
    """Deactivate the (membership, role) assignment if it exists and is
    active. Returns the assignment (whatever its resulting state) or None
    if no such assignment row exists at all. Never deletes the row -
    deactivation only, consistent with the rest of this codebase.
    """
    try:
        assignment = MembershipRole.objects.select_for_update().get(
            membership=membership, role=role
        )
    except MembershipRole.DoesNotExist:
        return None
    if assignment.is_active:
        assignment.is_active = False
        assignment.save(update_fields=["is_active", "updated_at"])
    return assignment


@transaction.atomic
def assign_store_role(membership, role):
    """Assign `role` to `membership`, idempotently. Mirrors assign_role()
    above exactly, for StoreRoleAssignment/StoreMembership/StoreRole
    instead of MembershipRole/CompanyMembership/CompanyRole.
    """
    if membership.store_id != role.store_id:
        raise ValidationError("Role and membership must belong to the same store.")

    assignment, created = StoreRoleAssignment.objects.select_for_update().get_or_create(
        membership=membership, role=role
    )
    if not created and not assignment.is_active:
        assignment.is_active = True
        assignment.save(update_fields=["is_active", "updated_at"])
    return assignment


@transaction.atomic
def deactivate_store_role_assignment(membership, role):
    """Mirrors deactivate_role_assignment() above exactly."""
    try:
        assignment = StoreRoleAssignment.objects.select_for_update().get(
            membership=membership, role=role
        )
    except StoreRoleAssignment.DoesNotExist:
        return None
    if assignment.is_active:
        assignment.is_active = False
        assignment.save(update_fields=["is_active", "updated_at"])
    return assignment


@transaction.atomic
def create_company_role(*, actor, company, code, name, description=""):
    """New roles always start with no permissions - assigning any is a
    separate, explicit call to replace_role_permissions() below. Company
    comes only as a parameter here, never from request data at the view
    layer - see apps.permissions.views.CompanyRoleListCreateView.
    """
    role = CompanyRole(company=company, code=code, name=name, description=description)
    role.save()  # normalises code/name and validates via CompanyRole.clean()
    record(
        actor=actor,
        action="role.created",
        target_type="company_role",
        target_id=role.id,
        company=company,
        after={"code": role.code, "is_active": True, **_role_snapshot(role)},
    )
    return role


@transaction.atomic
def update_company_role(*, actor, role, data):
    """Apply only the changed fields from `data` (already restricted to
    ROLE_TRACKED_FIELDS - name/description - by the caller's serializer;
    `code` and `company` are immutable through this API). Re-checked after
    save() too, same reasoning as apps.companies.services.update_company:
    CompanyRole.save() strips whitespace, so a whitespace-only change must
    not be treated as a real one.
    """
    before = _role_snapshot(role)
    changed = {field: value for field, value in data.items() if getattr(role, field) != value}
    if not changed:
        return role

    for field, value in changed.items():
        setattr(role, field, value)
    role.save()

    after = _role_snapshot(role)
    if before == after:
        return role

    record(
        actor=actor,
        action="role.updated",
        target_type="company_role",
        target_id=role.id,
        company=role.company,
        before=before,
        after=after,
    )
    return role


@transaction.atomic
def activate_company_role(*, actor, role):
    if role.is_active:
        return role
    role.is_active = True
    role.save(update_fields=["is_active", "updated_at"])
    record(
        actor=actor,
        action="role.activated",
        target_type="company_role",
        target_id=role.id,
        company=role.company,
        before={"is_active": False},
        after={"is_active": True},
    )
    return role


@transaction.atomic
def deactivate_company_role(*, actor, role):
    """Deactivating a role immediately removes its contribution to
    effective_permission_codes() (which already requires
    company_roles__is_active=True) on the very next lookup - no separate
    write to MembershipRole rows is needed or performed. Those assignment
    rows, and their own is_active state, are left untouched, so
    reactivating this role later restores any of them that are still
    individually active.
    """
    if not role.is_active:
        return role
    role.is_active = False
    role.save(update_fields=["is_active", "updated_at"])
    record(
        actor=actor,
        action="role.deactivated",
        target_type="company_role",
        target_id=role.id,
        company=role.company,
        before={"is_active": True},
        after={"is_active": False},
    )
    return role


@transaction.atomic
def create_store_role(*, actor, store, code, name, description=""):
    """Mirrors create_company_role() exactly, for StoreRole/SharedStore."""
    role = StoreRole(store=store, code=code, name=name, description=description)
    role.save()  # normalises code/name and validates via StoreRole.clean()
    record(
        actor=actor,
        action="store_role.created",
        target_type="store_role",
        target_id=role.id,
        store=store,
        after={"code": role.code, "is_active": True, **_role_snapshot(role)},
    )
    return role


@transaction.atomic
def update_store_role(*, actor, role, data):
    """Mirrors update_company_role() exactly."""
    before = _role_snapshot(role)
    changed = {field: value for field, value in data.items() if getattr(role, field) != value}
    if not changed:
        return role

    for field, value in changed.items():
        setattr(role, field, value)
    role.save()

    after = _role_snapshot(role)
    if before == after:
        return role

    record(
        actor=actor,
        action="store_role.updated",
        target_type="store_role",
        target_id=role.id,
        store=role.store,
        before=before,
        after=after,
    )
    return role


@transaction.atomic
def activate_store_role(*, actor, role):
    if role.is_active:
        return role
    role.is_active = True
    role.save(update_fields=["is_active", "updated_at"])
    record(
        actor=actor,
        action="store_role.activated",
        target_type="store_role",
        target_id=role.id,
        store=role.store,
        before={"is_active": False},
        after={"is_active": True},
    )
    return role


@transaction.atomic
def deactivate_store_role(*, actor, role):
    """Mirrors deactivate_company_role() exactly - removes this role's
    contribution to effective_store_permission_codes() on the very next
    lookup, without touching StoreRoleAssignment rows.
    """
    if not role.is_active:
        return role
    role.is_active = False
    role.save(update_fields=["is_active", "updated_at"])
    record(
        actor=actor,
        action="store_role.deactivated",
        target_type="store_role",
        target_id=role.id,
        store=role.store,
        before={"is_active": True},
        after={"is_active": False},
    )
    return role


@transaction.atomic
def _replace_role_permission_set(
    *, actor, role, permission_codes, scope, action, target_type, company=None, store=None
):
    """Shared implementation behind replace_role_permissions() (COMPANY)
    and replace_store_role_permissions() (STORE) - identical validation/
    locking/no-op rules, differing only in which scope of
    PermissionDefinition rows may be resolved and which audit
    company/store context applies. See replace_role_permissions()'s
    docstring for the full rule set (normalisation, duplicate collapsing,
    unknown-vs-inactive-code separation, no-partial-write, locking,
    no-op suppression) - all of it applies here unchanged, plus:

    - `scope` additionally restricts which PermissionDefinition rows can
      ever be resolved: a code that exists but belongs to the *other*
      scope is indistinguishable from a code that does not exist at all
      (both fall into "unknown permission code(s)") - this is what makes
      "company services must reject STORE permissions" (and vice versa)
      true without a separate error path or message that would leak
      which scope a foreign code actually belongs to.
    """
    role = type(role).objects.select_for_update().get(pk=role.pk)

    normalized_codes = {normalize_permission_code(code) for code in permission_codes}

    definitions = list(
        PermissionDefinition.objects.filter(code__in=normalized_codes, scope=scope)
    )
    found_codes = {definition.code for definition in definitions}

    missing_codes = sorted(normalized_codes - found_codes)
    if missing_codes:
        raise ValidationError({"permission_codes": f"Unknown permission code(s): {missing_codes}"})

    inactive_codes = sorted(definition.code for definition in definitions if not definition.is_active)
    if inactive_codes:
        raise ValidationError({"permission_codes": f"Inactive permission code(s): {inactive_codes}"})

    before_codes = sorted(role.permissions.values_list("code", flat=True))
    after_codes = sorted(found_codes)

    if before_codes == after_codes:
        return role, after_codes

    role.permissions.set(definitions)

    record(
        actor=actor,
        action=action,
        target_type=target_type,
        target_id=role.id,
        company=company,
        store=store,
        before={"permission_codes": before_codes},
        after={"permission_codes": after_codes},
    )
    return role, after_codes


def replace_role_permissions(*, actor, role, permission_codes):
    """Atomically replace a CompanyRole's entire permission set with
    exactly the given codes. Only codes resolving to an existing, active,
    scope=COMPANY PermissionDefinition are accepted - a code that exists
    but is scope=STORE is rejected the same way an unknown code is (see
    _replace_role_permission_set's docstring). See that function for the
    full normalisation/duplicate/locking/no-op rule set.
    """
    return _replace_role_permission_set(
        actor=actor,
        role=role,
        permission_codes=permission_codes,
        scope=PermissionDefinition.Scope.COMPANY,
        action="role.permissions_replaced",
        target_type="company_role",
        company=role.company,
    )


def replace_store_role_permissions(*, actor, role, permission_codes):
    """Atomically replace a StoreRole's entire permission set with exactly
    the given codes. Only codes resolving to an existing, active,
    scope=STORE PermissionDefinition are accepted - a code that exists but
    is scope=COMPANY is rejected the same way an unknown code is. See
    _replace_role_permission_set's docstring for the full rule set.
    """
    return _replace_role_permission_set(
        actor=actor,
        role=role,
        permission_codes=permission_codes,
        scope=PermissionDefinition.Scope.STORE,
        action="store_role.permissions_replaced",
        target_type="store_role",
        store=role.store,
    )
