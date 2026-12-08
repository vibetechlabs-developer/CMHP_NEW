from django.contrib.auth import get_user_model
from django.db import transaction

from apps.audit.services import record
from apps.companies.models import CompanyMembership
from apps.permissions.models import MembershipRole
from apps.permissions.services import assign_role as _assign_role
from apps.permissions.services import deactivate_role_assignment as _deactivate_role_assignment
from apps.permissions.services import seed_user_page_access

User = get_user_model()

USER_TRACKED_FIELDS = [
    "username",
    "email",
    "first_name",
    "last_name",
    "phone",
    "employee_id",
    "department",
    "common_inventory_access",
    "designation",
    "joining_date",
    "employment_status",
    "shift",
    "role",
]


def _user_snapshot(user):
    # Dates are stored as ISO strings so the audit JSON stays serializable.
    snapshot = {}
    for field in USER_TRACKED_FIELDS:
        value = getattr(user, field)
        snapshot[field] = value.isoformat() if hasattr(value, "isoformat") else value
    return snapshot


@transaction.atomic
def create_user(
    *,
    actor,
    username,
    email,
    initial_password,
    first_name="",
    last_name="",
    phone="",
    employee_id="",
    department="",
    common_inventory_access=False,
    designation="",
    joining_date=None,
    employment_status=User.EmploymentStatus.ACTIVE,
    shift="",
    role="",
    **extra_kwargs,
):
    """Create a user via Django's normal user-creation path. When `role` is
    provided, seeds UserPageAccess ticks from the role defaults; ADMIN also
    grants is_superuser=True.
    """
    if not employee_id:
        count = User.objects.count() + 1
        employee_id = f"EMP-{count:03d}"

    normalized_role = (role or "").strip().upper()
    is_admin_role = normalized_role == "ADMIN"

    user = User.objects.create_user(
        username=username,
        email=email,
        password=initial_password,
        first_name=first_name,
        last_name=last_name,
        phone=phone,
        employee_id=employee_id,
        department=department,
        common_inventory_access=common_inventory_access,
        designation=designation,
        joining_date=joining_date,
        employment_status=employment_status,
        shift=shift,
        role=normalized_role,
        is_superuser=is_admin_role,
        is_staff=is_admin_role,
    )
    if normalized_role:
        seed_user_page_access(user, role_code=normalized_role, actor=actor, sync_store=True)

    record(
        actor=actor,
        action="user.created",
        target_type="user",
        target_id=user.id,
        after=_user_snapshot(user),
    )
    return user


@transaction.atomic
def update_user(*, actor, user, data):
    """Apply only the changed fields from `data` (already restricted to
    USER_TRACKED_FIELDS by the caller's serializer). Changing `role` updates
    the role label (and ADMIN superuser flag) WITHOUT changing page access ticks.
    """
    before = _user_snapshot(user)
    changed = {field: value for field, value in data.items() if getattr(user, field) != value}
    if not changed:
        return user

    update_fields = [*changed.keys(), "updated_at"]
    for field, value in changed.items():
        setattr(user, field, value)

    if "role" in changed:
        new_role = (changed["role"] or "").strip().upper()
        if new_role == "ADMIN" and not user.is_superuser:
            user.is_superuser = True
            user.is_staff = True
            update_fields.extend(["is_superuser", "is_staff"])
        elif new_role and new_role != "ADMIN" and user.is_superuser:
            user.is_superuser = False
            update_fields.append("is_superuser")

    user.save(update_fields=list(dict.fromkeys(update_fields)))

    record(
        actor=actor,
        action="user.updated",
        target_type="user",
        target_id=user.id,
        before=before,
        after=_user_snapshot(user),
    )
    return user


@transaction.atomic
def set_user_password(*, actor, user, new_password):
    """Reset a user's password (superuser action). The new password is
    validated against Django's configured AUTH_PASSWORD_VALIDATORS before
    being applied. Never stored or logged in plaintext.
    """
    from django.contrib.auth.password_validation import validate_password

    validate_password(new_password, user=user)
    user.set_password(new_password)
    user.save(update_fields=["password"])
    record(
        actor=actor,
        action="user.password_reset",
        target_type="user",
        target_id=user.id,
        after={"password_reset_by": str(actor)},
    )
    return user


@transaction.atomic
def activate_user(*, actor, user):
    if user.is_active:
        return user
    user.is_active = True
    user.save(update_fields=["is_active", "updated_at"])
    record(
        actor=actor,
        action="user.activated",
        target_type="user",
        target_id=user.id,
        before={"is_active": False},
        after={"is_active": True},
    )
    return user


@transaction.atomic
def deactivate_user(*, actor, user):
    if not user.is_active:
        return user
    user.is_active = False
    user.save(update_fields=["is_active", "updated_at"])
    record(
        actor=actor,
        action="user.deactivated",
        target_type="user",
        target_id=user.id,
        before={"is_active": True},
        after={"is_active": False},
    )
    return user


@transaction.atomic
def assign_company_membership(*, actor, user, company):
    """Assign (or reactivate) `user`'s membership in `company`.

    Returns (membership, created) - created is True only for a genuinely
    new row (HTTP 201 at the view layer); reactivating an inactive row or
    calling this again on an already-active row both return created=False
    (HTTP 200) - and only the reactivation case, not the already-active
    no-op case, adds an audit entry.
    """
    existing = CompanyMembership.objects.filter(user=user, company=company).first()
    was_active = existing.is_active if existing else None

    membership = CompanyMembership.objects.activate(user=user, company=company)
    created = existing is None

    if created:
        record(
            actor=actor,
            action="membership.created",
            target_type="company_membership",
            target_id=membership.id,
            company=company,
            after={"user_id": user.id, "company_id": company.id, "is_active": True},
        )
    elif was_active is False:
        record(
            actor=actor,
            action="membership.reactivated",
            target_type="company_membership",
            target_id=membership.id,
            company=company,
            before={"is_active": False},
            after={"is_active": True},
        )
    return membership, created


@transaction.atomic
def deactivate_company_membership(*, actor, membership):
    if not membership.is_active:
        return membership
    membership.is_active = False
    membership.save(update_fields=["is_active", "updated_at"])
    record(
        actor=actor,
        action="membership.deactivated",
        target_type="company_membership",
        target_id=membership.id,
        company=membership.company,
        before={"is_active": True},
        after={"is_active": False},
    )
    return membership


@transaction.atomic
def assign_membership_role(*, actor, membership, role):
    """Thin audited wrapper around apps.permissions.services.assign_role() -
    reused as-is (not reimplemented), which already enforces the
    same-company invariant and idempotent get_or_create/reactivate
    behaviour. Only the "was this actually new/reactivated" distinction
    needed for HTTP 201 vs 200 and for skipping the audit entry on a true
    no-op is added here.
    """
    existing = MembershipRole.objects.filter(membership=membership, role=role).first()
    was_active = existing.is_active if existing else None

    assignment = _assign_role(membership, role)
    created = existing is None

    if created:
        record(
            actor=actor,
            action="role_assignment.created",
            target_type="membership_role",
            target_id=assignment.id,
            company=membership.company,
            after={"membership_id": membership.id, "role_id": role.id, "is_active": True},
        )
    elif was_active is False:
        record(
            actor=actor,
            action="role_assignment.reactivated",
            target_type="membership_role",
            target_id=assignment.id,
            company=membership.company,
            before={"is_active": False},
            after={"is_active": True},
        )
    return assignment, created


@transaction.atomic
def deactivate_membership_role(*, actor, membership, role):
    existing = MembershipRole.objects.filter(membership=membership, role=role).first()
    if existing is None:
        return None
    was_active = existing.is_active

    assignment = _deactivate_role_assignment(membership, role)

    if was_active:
        record(
            actor=actor,
            action="role_assignment.deactivated",
            target_type="membership_role",
            target_id=assignment.id,
            company=membership.company,
            before={"is_active": True},
            after={"is_active": False},
        )
    return assignment
