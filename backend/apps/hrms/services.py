import calendar
import re
from datetime import date, datetime, time, timedelta
from decimal import Decimal, ROUND_HALF_UP
from zoneinfo import ZoneInfo

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q, Sum
from django.utils import timezone

from apps.audit.services import record as audit_record
from apps.companies.models import Company
from apps.hrms.models import (
    AttendanceRecord,
    AttendanceRegularization,
    Department,
    EmployeeProfile,
    EmployeeShiftAssignment,
    Holiday,
    HrmsCompanySettings,
    LeaveBalanceLedger,
    LeaveRequest,
    LeaveType,
    PayrollAdjustment,
    PayrollRecord,
    PayrollRun,
    SalaryStructure,
    Shift,
)

User = get_user_model()
IST = ZoneInfo("Asia/Kolkata")
WEEKDAY_TOKENS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]  # python date.weekday(): Mon=0..Sun=6


def _round2(val):
    return Decimal(val).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _round1(val):
    return Decimal(val).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def get_company_settings(company_id):
    settings_obj, _ = HrmsCompanySettings.objects.get_or_create(company_id=company_id)
    return settings_obj


def is_payroll_locked(company_id, month_str):
    return PayrollRun.objects.filter(
        company_id=company_id,
        month=month_str,
        status__in=["PROCESSED", "APPROVED", "PAID"],
    ).exists()


def _weekly_off_weekdays(shift):
    raw = (shift.weekly_off if shift and shift.weekly_off else "Sunday") or "Sunday"
    tokens = [
        tok.strip().lower()[:3]
        for tok in re.split(r"[,/&]|\band\b", raw, flags=re.IGNORECASE)
        if tok.strip()
    ]
    indices = set()
    for tok in tokens:
        if tok in WEEKDAY_TOKENS:
            indices.add(WEEKDAY_TOKENS.index(tok))
    if not indices:
        indices.add(6)  # Sunday
    return indices


def get_effective_shift(user, company_id, target_date):
    assignment = (
        EmployeeShiftAssignment.objects.filter(
            company_id=company_id,
            user=user,
            effective_from__lte=target_date,
        )
        .filter(Q(effective_to__isnull=True) | Q(effective_to__gte=target_date))
        .select_related("shift")
        .order_by("-effective_from", "-id")
        .first()
    )
    if assignment:
        return assignment.shift
    profile = getattr(user, "employee_profile", None)
    return profile.shift if profile else None


def _parse_local_dt(att_date, val):
    """Parse a date/datetime/time input into an aware IST datetime."""
    if val is None or val == "":
        return None
    if isinstance(val, datetime):
        if timezone.is_naive(val):
            return val.replace(tzinfo=IST)
        return val.astimezone(IST)
    if isinstance(val, time):
        return datetime.combine(att_date, val, tzinfo=IST)
    s = str(val).strip()
    if not s:
        return None
    # Handle HH:MM or HH:MM:SS
    if len(s) <= 8 and ":" in s and "T" not in s and "-" not in s:
        parts = [int(p) for p in s.split(":")]
        t = time(parts[0], parts[1], parts[2] if len(parts) > 2 else 0)
        return datetime.combine(att_date, t, tzinfo=IST)
    # ISO string
    if s.endswith("Z"):
        dt = datetime.fromisoformat(s[:-1]).replace(tzinfo=timezone.utc)
        return dt.astimezone(IST)
    dt = datetime.fromisoformat(s)
    if timezone.is_naive(dt):
        return dt.replace(tzinfo=IST)
    return dt.astimezone(IST)


def compute_attendance_metrics(*, company_id, user, att_date, check_in, check_out, status=None, shift=None):
    """Compute working_hours, overtime_hours, is_late, is_early_exit, and auto status from shift rules."""
    if shift is None:
        shift = get_effective_shift(user, company_id, att_date)

    ci = _parse_local_dt(att_date, check_in)
    co = _parse_local_dt(att_date, check_out)

    is_overnight = bool(shift and (shift.is_overnight or shift.end_time < shift.start_time))

    if ci and co and co <= ci:
        if is_overnight:
            co = co + timedelta(days=1)
        else:
            raise ValidationError("Check-out time cannot be earlier than check-in time.")

    working_hours = Decimal("0.00")
    overtime_hours = Decimal("0.00")
    is_late = False
    is_early_exit = False

    half_day_thresh = float(shift.half_day_hours) if shift else 4.0
    break_hours = (shift.break_minutes / 60.0) if (shift and shift.break_minutes) else 0.0
    ot_after = float(shift.overtime_after_hours) if shift else 8.0

    if ci and co:
        gross_hours = max(0.0, (co - ci).total_seconds() / 3600.0)
        net_hours = max(0.0, gross_hours - break_hours) if gross_hours > half_day_thresh else gross_hours
        working_hours = _round2(net_hours)
        if net_hours > ot_after:
            overtime_hours = _round2(net_hours - ot_after)

    if shift and ci:
        ci_local = ci.astimezone(IST)
        shift_start_dt = datetime.combine(ci_local.date(), shift.start_time, tzinfo=IST)
        grace_limit = shift_start_dt + timedelta(minutes=int(shift.grace_period_mins or 0))
        if ci_local > grace_limit:
            is_late = True

    if shift and co:
        co_local = co.astimezone(IST)
        end_date = att_date + timedelta(days=1) if is_overnight else att_date
        shift_end_dt = datetime.combine(end_date, shift.end_time, tzinfo=IST)
        if co_local < shift_end_dt:
            is_early_exit = True

    explicit_fixed = {"ABSENT", "LEAVE", "HOLIDAY", "WEEKLY_OFF", "WFH"}
    final_status = status
    if not final_status or final_status == "PRESENT":
        if final_status in explicit_fixed:
            pass
        elif ci and co:
            if float(working_hours) < half_day_thresh:
                final_status = "HALF_DAY"
            elif is_late:
                final_status = "LATE"
            elif is_early_exit:
                final_status = "EARLY_EXIT"
            else:
                final_status = "PRESENT"
        elif ci and not co:
            today = timezone.localdate()
            if att_date < today:
                final_status = "MISSING_PUNCH"
            elif is_late:
                final_status = "LATE"
            else:
                final_status = "PRESENT"
        else:
            final_status = final_status or "PRESENT"
    else:
        if final_status == "LATE":
            is_late = True
        elif final_status == "EARLY_EXIT":
            is_early_exit = True

    return {
        "check_in": ci,
        "check_out": co,
        "shift": shift,
        "working_hours": working_hours,
        "overtime_hours": overtime_hours,
        "is_late": is_late,
        "is_early_exit": is_early_exit,
        "status": final_status,
    }


def get_dashboard_summary(company_id):
    """Dynamically calculate live HRMS statistics and KPIs strictly scoped to company_id."""
    today = timezone.localdate()
    today_str = today.isoformat()
    current_month_prefix = today_str[:7]

    company_users_qs = (
        User.objects.filter(
            company_memberships__company_id=company_id,
            company_memberships__is_active=True,
            is_active=True,
        )
        .select_related("employee_profile", "employee_profile__department")
        .distinct()
    )
    users_list = list(company_users_qs)
    user_ids = [u.id for u in users_list]
    total_employees = len(user_ids)

    today_attendance = AttendanceRecord.objects.filter(
        company_id=company_id,
        user_id__in=user_ids,
        date=today,
    )
    present_count = today_attendance.filter(
        status__in=["PRESENT", "LATE", "HALF_DAY", "WFH", "EARLY_EXIT"]
    ).count()
    late_today = today_attendance.filter(Q(status="LATE") | Q(is_late=True)).count()

    on_leave_count = LeaveRequest.objects.filter(
        company_id=company_id,
        user_id__in=user_ids,
        status="APPROVED",
        from_date__lte=today,
        to_date__gte=today,
    ).count()

    explicit_absent = today_attendance.filter(status="ABSENT").count()
    absent_count = max(explicit_absent, max(0, total_employees - present_count - on_leave_count))

    new_joiners = company_users_qs.filter(
        joining_date__year=today.year,
        joining_date__month=today.month,
    ).count()

    pending_leaves_qs = LeaveRequest.objects.filter(
        company_id=company_id,
        status="PENDING",
    ).select_related("user", "leave_type")
    pending_leaves_count = pending_leaves_qs.count()

    pending_regularizations_count = AttendanceRegularization.objects.filter(
        company_id=company_id,
        status="PENDING",
    ).count()

    # Attendance Trend (Last 7 Days)
    attendance_trend = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        count = AttendanceRecord.objects.filter(
            company_id=company_id,
            user_id__in=user_ids,
            date=d,
            status__in=["PRESENT", "LATE", "HALF_DAY", "WFH", "EARLY_EXIT"],
        ).count()
        attendance_trend.append({"label": d.strftime("%a, %d %b"), "value": count, "date": d.isoformat()})

    # Department-wise headcount (handles both FK and User.department string)
    dept_counts = {}
    for u in users_list:
        profile = getattr(u, "employee_profile", None)
        dname = None
        if profile and profile.department:
            dname = profile.department.name
        elif (u.department or "").strip():
            dname = u.department.strip()
        if dname:
            dept_counts[dname] = dept_counts.get(dname, 0) + 1

    colors = ["#0284c7", "#0d9488", "#8b5cf6", "#f59e0b", "#ec4899", "#10b981"]
    dept_headcount = [
        {"name": name, "label": name, "count": cnt, "value": cnt, "color": colors[i % len(colors)]}
        for i, (name, cnt) in enumerate(sorted(dept_counts.items(), key=lambda x: (-x[1], x[0])))
    ]

    # Leave distribution by type (for current year/month approved + pending)
    leave_types = LeaveType.objects.filter(Q(company_id=company_id) | Q(company__isnull=True), is_active=True)
    leave_distribution = []
    for i, lt in enumerate(leave_types):
        count = LeaveRequest.objects.filter(
            company_id=company_id,
            user_id__in=user_ids,
            leave_type=lt,
            status="APPROVED",
            from_date__year=today.year,
        ).count()
        if count > 0:
            leave_distribution.append({
                "code": lt.code,
                "label": lt.name,
                "value": count,
                "color": colors[i % len(colors)],
            })

    upcoming_holidays = list(
        Holiday.objects.filter(
            Q(company_id=company_id) | Q(company__isnull=True),
            date__gte=today,
        )
        .order_by("date")[:5]
        .values("id", "name", "date", "holiday_type", "description", "is_optional")
    )

    celebrations = []
    for u in users_list:
        profile = getattr(u, "employee_profile", None)
        emp_name = f"{u.first_name} {u.last_name}".strip() or u.username
        if profile and profile.dob and profile.dob.month == today.month:
            celebrations.append({
                "type": "BIRTHDAY",
                "name": emp_name,
                "date": profile.dob.strftime("%d %b"),
                "avatar": "🎂",
            })
        if u.joining_date and u.joining_date.month == today.month:
            years = today.year - u.joining_date.year
            if years > 0:
                celebrations.append({
                    "type": "ANNIVERSARY",
                    "name": emp_name,
                    "date": f"{years} yr{'s' if years > 1 else ''}",
                    "avatar": "🎉",
                })

    pending_approvals = []
    for req in pending_leaves_qs.order_by("-created_at")[:5]:
        emp_name = f"{req.user.first_name} {req.user.last_name}".strip() or req.user.username
        pending_approvals.append({
            "id": req.id,
            "user_id": req.user_id,
            "employee_name": emp_name,
            "leave_type": req.leave_type.name if req.leave_type else "Leave",
            "from_date": req.from_date.isoformat(),
            "to_date": req.to_date.isoformat(),
            "days": float(req.days),
            "reason": req.reason,
        })

    payroll_run = PayrollRun.objects.filter(company_id=company_id, month=current_month_prefix).first()
    current_month_payroll = {
        "month": current_month_prefix,
        "status": payroll_run.status if payroll_run else "DRAFT",
        "totalNet": float(payroll_run.total_net) if payroll_run else 0.0,
        "employeeCount": payroll_run.employee_count if payroll_run else 0,
    }

    return {
        "kpis": {
            "totalEmployees": total_employees,
            "presentToday": present_count,
            "lateToday": late_today,
            "onLeaveToday": on_leave_count,
            "absentToday": absent_count,
            "newJoiners": new_joiners,
            "pendingLeaveRequests": pending_leaves_count,
            "pendingRegularizations": pending_regularizations_count,
        },
        "currentMonthPayroll": current_month_payroll,
        "attendanceTrend": attendance_trend,
        "departmentHeadcount": dept_headcount,
        "leaveDistribution": leave_distribution,
        "upcomingHolidays": upcoming_holidays,
        "celebrations": celebrations[:6],
        "pendingApprovals": pending_approvals,
    }


@transaction.atomic
def do_check_in(*, user, company_id, actor=None):
    """Mark check-in for the employee today, strictly scoped by (company_id, user, date)."""
    today = timezone.localdate()
    month_str = today.strftime("%Y-%m")
    if is_payroll_locked(company_id, month_str):
        raise ValidationError(f"Payroll for {month_str} is locked. Attendance check-in is disabled.")

    now = timezone.now()
    record, created = AttendanceRecord.objects.get_or_create(
        company_id=company_id,
        user=user,
        date=today,
        defaults={
            "check_in": now,
            "status": "PRESENT",
            "working_hours": Decimal("0.00"),
            "is_manual": False,
        },
    )

    if not created and record.check_in:
        raise ValidationError("Already checked in today for this company.")

    metrics = compute_attendance_metrics(
        company_id=company_id,
        user=user,
        att_date=today,
        check_in=now,
        check_out=record.check_out,
    )
    record.check_in = metrics["check_in"]
    record.shift = metrics["shift"]
    record.is_late = metrics["is_late"]
    record.status = metrics["status"]
    record.save()

    company = Company.objects.get(pk=company_id)
    audit_record(
        actor=actor or user,
        action="hrms.attendance.check_in",
        target_type="AttendanceRecord",
        target_id=record.id,
        company=company,
        after={"user": user.id, "date": today.isoformat(), "status": record.status},
    )
    return record


@transaction.atomic
def do_check_out(*, user, company_id, actor=None):
    """Mark check-out for the employee today and compute working/overtime/half-day/early-exit."""
    today = timezone.localdate()
    month_str = today.strftime("%Y-%m")
    if is_payroll_locked(company_id, month_str):
        raise ValidationError(f"Payroll for {month_str} is locked. Attendance check-out is disabled.")

    now = timezone.now()
    record = AttendanceRecord.objects.filter(company_id=company_id, user=user, date=today).first()
    if not record or not record.check_in:
        raise ValidationError("No active check-in found for today. Please check in first.")

    if record.check_out:
        raise ValidationError("Already checked out today.")

    metrics = compute_attendance_metrics(
        company_id=company_id,
        user=user,
        att_date=today,
        check_in=record.check_in,
        check_out=now,
        shift=record.shift,
    )
    record.check_out = metrics["check_out"]
    record.working_hours = metrics["working_hours"]
    record.overtime_hours = metrics["overtime_hours"]
    record.is_late = metrics["is_late"]
    record.is_early_exit = metrics["is_early_exit"]
    record.shift = metrics["shift"]
    if record.status not in ["LEAVE", "HOLIDAY", "WEEKLY_OFF"]:
        record.status = metrics["status"]
    record.save()

    company = Company.objects.get(pk=company_id)
    audit_record(
        actor=actor or user,
        action="hrms.attendance.check_out",
        target_type="AttendanceRecord",
        target_id=record.id,
        company=company,
        after={
            "user": user.id,
            "date": today.isoformat(),
            "status": record.status,
            "working_hours": str(record.working_hours),
            "overtime_hours": str(record.overtime_hours),
        },
    )
    return record


def calculate_leave_days(company_id, user, from_date, to_date, is_half_day=False):
    if to_date < from_date:
        return Decimal("0.0")
    if is_half_day:
        return Decimal("0.5")

    settings_obj = get_company_settings(company_id)
    if settings_obj.sandwich_rule:
        return Decimal((to_date - from_date).days + 1)

    shift = get_effective_shift(user, company_id, from_date)
    off_weekdays = _weekly_off_weekdays(shift)
    holidays = set(
        Holiday.objects.filter(
            Q(company_id=company_id) | Q(company__isnull=True),
            date__gte=from_date,
            date__lte=to_date,
            is_optional=False,
        ).values_list("date", flat=True)
    )

    days = 0
    curr = from_date
    while curr <= to_date:
        if curr.weekday() not in off_weekdays and curr not in holidays:
            days += 1
        curr += timedelta(days=1)
    return Decimal(days)


def get_leave_balances(company_id, user, year):
    """Compute per-leave-type balances combining policy quota, ledger entries, and approved leaves."""
    leave_types = LeaveType.objects.filter(
        Q(company_id=company_id) | Q(company__isnull=True),
        is_active=True,
    ).order_by("name")

    results = []
    for lt in leave_types:
        ledger_qs = LeaveBalanceLedger.objects.filter(
            company_id=company_id,
            user=user,
            leave_type=lt,
            year=year,
        )
        has_opening = ledger_qs.filter(entry_type="OPENING").exists()
        base_quota = Decimal("0.0") if has_opening else Decimal(lt.days_allowed or 0)

        credits = ledger_qs.filter(
            entry_type__in=["OPENING", "ACCRUAL", "CARRY_FORWARD", "ADJUSTMENT"]
        ).aggregate(total=Sum("days"))["total"] or Decimal("0.0")

        total_entitled = base_quota + credits

        # Sum approved requests in that year so pre-existing approved requests before ledger are always accurate
        approved_used = LeaveRequest.objects.filter(
            company_id=company_id,
            user=user,
            leave_type=lt,
            status="APPROVED",
            from_date__year=year,
        ).aggregate(total=Sum("days"))["total"] or Decimal("0.0")

        pending_days = LeaveRequest.objects.filter(
            company_id=company_id,
            user=user,
            leave_type=lt,
            status="PENDING",
            from_date__year=year,
        ).aggregate(total=Sum("days"))["total"] or Decimal("0.0")

        remaining = max(Decimal("0.0"), total_entitled - approved_used)
        results.append({
            "leave_type": lt.id,
            "leave_type_id": lt.id,
            "name": lt.name,
            "leave_type_name": lt.name,
            "code": lt.code,
            "is_paid": lt.is_paid,
            "is_carry_forward": lt.is_carry_forward,
            "days_allowed": float(lt.days_allowed),
            "entitled": float(total_entitled),
            "total_credited": float(total_entitled),
            "used": float(approved_used),
            "pending": float(pending_days),
            "remaining": float(remaining),
        })
    return results


@transaction.atomic
def decide_leave_request(*, leave_request, decision, actioned_by, rejection_reason=""):
    """Approve or reject leave request, record ledger deduction, and sync working-day attendance."""
    if decision not in ["APPROVED", "REJECTED"]:
        raise ValidationError("Decision must be APPROVED or REJECTED.")
    if leave_request.status != "PENDING":
        raise ValidationError(f"Only PENDING leave requests can be decided (current: {leave_request.status}).")

    company = leave_request.company
    settings_obj = get_company_settings(company.id)

    # Check payroll lock across leave range
    curr = leave_request.from_date
    while curr <= leave_request.to_date:
        m_str = curr.strftime("%Y-%m")
        if is_payroll_locked(company.id, m_str):
            raise ValidationError(f"Cannot decide leave: payroll for {m_str} is locked.")
        curr += timedelta(days=1)

    if decision == "APPROVED" and leave_request.leave_type and leave_request.leave_type.is_paid:
        balances = {b["leave_type"]: b for b in get_leave_balances(company.id, leave_request.user, leave_request.from_date.year)}
        bal = balances.get(leave_request.leave_type_id)
        if bal and Decimal(str(leave_request.days)) > Decimal(str(bal["remaining"])):
            raise ValidationError(
                f"Insufficient leave balance ({bal['remaining']} day(s) remaining for {leave_request.leave_type.name})."
            )

    prev_status = leave_request.status
    leave_request.status = decision
    leave_request.actioned_by = actioned_by
    leave_request.actioned_at = timezone.now()
    if decision == "REJECTED":
        leave_request.rejection_reason = rejection_reason or ""
    leave_request.save()

    if decision == "APPROVED":
        if leave_request.leave_type:
            LeaveBalanceLedger.objects.create(
                company=company,
                user=leave_request.user,
                leave_type=leave_request.leave_type,
                year=leave_request.from_date.year,
                entry_type="DEDUCTION",
                days=-Decimal(leave_request.days),
                leave_request=leave_request,
                remarks=f"Approved leave {leave_request.from_date} to {leave_request.to_date}",
                actor=actioned_by,
            )

        shift = get_effective_shift(leave_request.user, company.id, leave_request.from_date)
        off_weekdays = _weekly_off_weekdays(shift)
        holidays = set(
            Holiday.objects.filter(
                Q(company_id=company.id) | Q(company__isnull=True),
                date__gte=leave_request.from_date,
                date__lte=leave_request.to_date,
                is_optional=False,
            ).values_list("date", flat=True)
        )

        curr = leave_request.from_date
        while curr <= leave_request.to_date:
            is_non_working = curr.weekday() in off_weekdays or curr in holidays
            if settings_obj.sandwich_rule or not is_non_working:
                AttendanceRecord.objects.update_or_create(
                    company=company,
                    user=leave_request.user,
                    date=curr,
                    defaults={
                        "status": "HALF_DAY" if leave_request.is_half_day else "LEAVE",
                        "notes": f"Approved {leave_request.leave_type.name if leave_request.leave_type else 'Leave'}: {leave_request.reason}",
                        "is_manual": True,
                    },
                )
            curr += timedelta(days=1)

    audit_record(
        actor=actioned_by,
        action=f"hrms.leave.{decision.lower()}",
        target_type="LeaveRequest",
        target_id=leave_request.id,
        company=company,
        before={"status": prev_status},
        after={"status": decision, "rejection_reason": leave_request.rejection_reason},
    )
    return leave_request


@transaction.atomic
def cancel_leave_request(*, leave_request, actor):
    """Cancel a pending or approved leave request, restoring balance & removing LEAVE attendance rows."""
    if leave_request.status in ("CANCELLED", "REJECTED"):
        raise ValidationError(f"Leave request is already {leave_request.status.lower()}.")

    company = leave_request.company
    curr = leave_request.from_date
    while curr <= leave_request.to_date:
        m_str = curr.strftime("%Y-%m")
        if is_payroll_locked(company.id, m_str):
            raise ValidationError(f"Cannot cancel leave: payroll for {m_str} is locked.")
        curr += timedelta(days=1)

    was_approved = leave_request.status == "APPROVED"
    prev_status = leave_request.status
    leave_request.status = "CANCELLED"
    leave_request.save(update_fields=["status", "updated_at"])

    if was_approved:
        if leave_request.leave_type:
            LeaveBalanceLedger.objects.create(
                company=company,
                user=leave_request.user,
                leave_type=leave_request.leave_type,
                year=leave_request.from_date.year,
                entry_type="RESTORATION",
                days=Decimal(leave_request.days),
                leave_request=leave_request,
                remarks=f"Cancelled approved leave {leave_request.from_date} to {leave_request.to_date}",
                actor=actor,
            )
        AttendanceRecord.objects.filter(
            company=company,
            user=leave_request.user,
            date__gte=leave_request.from_date,
            date__lte=leave_request.to_date,
            status__in=["LEAVE", "HALF_DAY"],
            is_manual=True,
        ).delete()

    audit_record(
        actor=actor,
        action="hrms.leave.cancelled",
        target_type="LeaveRequest",
        target_id=leave_request.id,
        company=company,
        before={"status": prev_status},
        after={"status": "CANCELLED"},
    )
    return leave_request


def compute_payroll_preview(company_id, month, unmarked_paid_override=None):
    """Compute live monthly payroll preview for all eligible company employees from DB records."""
    year, month_num = map(int, month.split("-"))
    days_in_month = calendar.monthrange(year, month_num)[1]
    start_date = date(year, month_num, 1)
    end_date = date(year, month_num, days_in_month)
    today = timezone.localdate()

    settings_obj = get_company_settings(company_id)
    unmarked_paid = settings_obj.unmarked_day_paid if unmarked_paid_override is None else bool(unmarked_paid_override)

    if settings_obj.working_days_basis == "FIXED_26":
        basis_days = Decimal("26.0")
    elif settings_obj.working_days_basis == "FIXED_30":
        basis_days = Decimal("30.0")
    else:
        basis_days = Decimal(days_in_month)

    users = (
        User.objects.filter(
            company_memberships__company_id=company_id,
            company_memberships__is_active=True,
            is_active=True,
        )
        .filter(Q(joining_date__isnull=True) | Q(joining_date__lte=end_date))
        .select_related("employee_profile", "employee_profile__shift", "employee_profile__department")
        .distinct()
        .order_by("username")
    )

    holiday_dates = set(
        Holiday.objects.filter(
            Q(company_id=company_id) | Q(company__isnull=True),
            date__gte=start_date,
            date__lte=end_date,
            is_optional=False,
        ).values_list("date", flat=True)
    )

    adjustments_map = {
        adj.user_id: adj
        for adj in PayrollAdjustment.objects.filter(company_id=company_id, month=month)
    }
    existing_records_map = {
        rec.user_id: rec
        for rec in PayrollRecord.objects.filter(company_id=company_id, month=month)
    }

    rows = []
    for u in users:
        profile = getattr(u, "employee_profile", None)
        if profile and profile.exit_date and profile.exit_date < start_date:
            continue

        salary = (
            SalaryStructure.objects.filter(
                company_id=company_id,
                user=u,
                is_active=True,
                effective_from__lte=end_date,
            )
            .order_by("-effective_from", "-id")
            .first()
        )
        if not salary:
            continue

        eligible_start = max(start_date, u.joining_date) if u.joining_date else start_date
        eligible_end = min(end_date, profile.exit_date) if (profile and profile.exit_date) else end_date

        att_map = {
            a.date: a
            for a in AttendanceRecord.objects.filter(
                company_id=company_id,
                user=u,
                date__gte=start_date,
                date__lte=end_date,
            )
        }
        approved_leaves = list(
            LeaveRequest.objects.filter(
                company_id=company_id,
                user=u,
                status="APPROVED",
                from_date__lte=end_date,
                to_date__gte=start_date,
            ).select_related("leave_type")
        )

        def leave_on(d):
            for lv in approved_leaves:
                if lv.from_date <= d <= lv.to_date:
                    return lv
            return None

        shift_for_month = get_effective_shift(u, company_id, eligible_start)
        off_weekdays = _weekly_off_weekdays(shift_for_month)

        present_days = Decimal("0.0")
        half_days = Decimal("0.0")
        late_days = Decimal("0.0")
        early_exit_days = Decimal("0.0")
        paid_leave_days = Decimal("0.0")
        unpaid_leave_days = Decimal("0.0")
        holiday_days = Decimal("0.0")
        weekly_off_days = Decimal("0.0")
        absent_days = Decimal("0.0")
        unmarked_days = Decimal("0.0")
        upcoming_days = Decimal("0.0")
        pre_post_unpaid = Decimal("0.0")
        total_ot_hours = Decimal("0.00")

        for day_num in range(1, days_in_month + 1):
            d = date(year, month_num, day_num)
            if d < eligible_start or d > eligible_end:
                pre_post_unpaid += Decimal("1.0")
                continue

            rec = att_map.get(d)
            if rec:
                total_ot_hours += Decimal(rec.overtime_hours or 0)
                if rec.is_late or rec.status == "LATE":
                    late_days += Decimal("1.0")
                if rec.is_early_exit or rec.status == "EARLY_EXIT":
                    early_exit_days += Decimal("1.0")

                if rec.status in ("PRESENT", "LATE", "WFH", "EARLY_EXIT"):
                    present_days += Decimal("1.0")
                elif rec.status == "HALF_DAY":
                    half_days += Decimal("1.0")
                elif rec.status == "LEAVE":
                    lv = leave_on(d)
                    is_paid = lv.leave_type.is_paid if (lv and lv.leave_type) else True
                    if is_paid:
                        paid_leave_days += Decimal("1.0")
                    else:
                        unpaid_leave_days += Decimal("1.0")
                elif rec.status == "HOLIDAY":
                    holiday_days += Decimal("1.0")
                elif rec.status == "WEEKLY_OFF":
                    weekly_off_days += Decimal("1.0")
                else:
                    absent_days += Decimal("1.0")
                continue

            if d.weekday() in off_weekdays:
                weekly_off_days += Decimal("1.0")
                continue
            if d in holiday_dates:
                holiday_days += Decimal("1.0")
                continue

            lv = leave_on(d)
            if lv:
                is_paid = lv.leave_type.is_paid if lv.leave_type else True
                if is_paid:
                    paid_leave_days += Decimal("1.0")
                else:
                    unpaid_leave_days += Decimal("1.0")
                continue

            if d > today:
                upcoming_days += Decimal("1.0")
            else:
                unmarked_days += Decimal("1.0")

        late_penalty_days = Decimal("0.0")
        if settings_obj.late_deduction_after_count > 0 and late_days >= settings_obj.late_deduction_after_count:
            groups = int(late_days // settings_obj.late_deduction_after_count)
            late_penalty_days = Decimal(groups) * Decimal(settings_obj.late_deduction_days)

        raw_payable = (
            present_days
            + half_days * Decimal("0.5")
            + paid_leave_days
            + holiday_days
            + weekly_off_days
            + upcoming_days
            + (unmarked_days if unmarked_paid else Decimal("0.0"))
            - late_penalty_days
        )
        payable_days = max(Decimal("0.0"), min(Decimal(days_in_month), raw_payable))
        unpaid_days = Decimal(days_in_month) - payable_days

        proration_factor = (payable_days / Decimal(days_in_month)) if days_in_month > 0 else Decimal("1.0")
        if settings_obj.working_days_basis != "CALENDAR_DAYS" and basis_days > 0:
            # Cap proration at 1.0 when fixed basis is used and employee worked >= basis
            proration_factor = min(Decimal("1.0"), payable_days / basis_days)

        base_basic = Decimal(salary.basic or 0)
        base_allow = Decimal(salary.allowances or 0)
        base_other = Decimal(salary.other or 0)
        base_inc = Decimal(salary.incentives or 0)
        base_bonus = Decimal(salary.bonus or 0)
        other_ded = Decimal(salary.deductions or 0)

        prorated_basic = _round2(base_basic * proration_factor)
        prorated_allow = _round2(base_allow * proration_factor)
        prorated_other = _round2(base_other * proration_factor)

        # Overtime pay based on daily/hourly basic rate
        shift_hours = Decimal(shift_for_month.full_day_hours) if shift_for_month else Decimal("8.0")
        hourly_rate = ((base_basic + base_allow) / basis_days / shift_hours) if (basis_days > 0 and shift_hours > 0) else Decimal("0.0")
        overtime_pay = _round2(total_ot_hours * hourly_rate * Decimal(settings_obj.overtime_multiplier or 1))

        gross = _round2(prorated_basic + prorated_allow + prorated_other + base_inc + base_bonus + overtime_pay)

        pf_ded = Decimal("0.00")
        if settings_obj.pf_enabled:
            pf_basis = min(prorated_basic, settings_obj.pf_wage_cap) if settings_obj.pf_wage_cap > 0 else prorated_basic
            pf_ded = _round2(pf_basis * (settings_obj.pf_employee_rate / Decimal("100")))

        esi_ded = Decimal("0.00")
        if settings_obj.esi_enabled and gross <= settings_obj.esi_gross_limit:
            esi_ded = _round2(gross * (settings_obj.esi_employee_rate / Decimal("100")))

        pt_ded = Decimal("0.00")
        if settings_obj.pt_enabled and gross > settings_obj.pt_slab_threshold:
            pt_ded = _round2(settings_obj.pt_amount)

        tds_ded = Decimal("0.00")
        if settings_obj.tds_enabled and settings_obj.tds_rate > 0:
            tds_ded = _round2(gross * (settings_obj.tds_rate / Decimal("100")))

        total_ded = _round2(pf_ded + esi_ded + pt_ded + tds_ded + other_ded)
        adj_obj = adjustments_map.get(u.id)
        adj_amt = Decimal(adj_obj.amount) if adj_obj else Decimal("0.00")
        net = max(Decimal("0.00"), _round2(gross - total_ded + adj_amt))

        existing_rec = existing_records_map.get(u.id)

        rows.append({
            "user": u.id,
            "employee_name": f"{u.first_name} {u.last_name}".strip() or u.username,
            "employee_code": u.employee_id or "",
            "department_name": (profile.department.name if profile and profile.department else u.department) or "",
            "designation_name": u.designation or "",
            "joining_date": u.joining_date.isoformat() if u.joining_date else None,
            "pan": profile.pan if profile else "",
            "bank_name": profile.bank_name if profile else "",
            "bank_account_number": profile.bank_account_number if profile else "",
            "bank_ifsc": profile.bank_ifsc if profile else "",
            "company": company_id,
            "month": month,
            "days_in_month": days_in_month,
            "total_working_days": days_in_month,
            "basis_days": float(basis_days),
            "present_days": float(present_days),
            "half_days": float(half_days),
            "late_days": float(late_days),
            "early_exit_days": float(early_exit_days),
            "paid_leave_days": float(paid_leave_days),
            "unpaid_leave_days": float(unpaid_leave_days),
            "holiday_days": float(holiday_days),
            "weekly_off_days": float(weekly_off_days),
            "absent_days": float(absent_days),
            "unmarked_days": float(unmarked_days),
            "upcoming_days": float(upcoming_days),
            "pre_post_unpaid_days": float(pre_post_unpaid),
            "payable_days": float(payable_days),
            "unpaid_days": float(unpaid_days),
            "overtime_hours": float(total_ot_hours),
            "overtime_pay": float(overtime_pay),
            "base_basic": float(base_basic),
            "base_allowances": float(base_allow),
            "basic": float(prorated_basic),
            "allowances": float(prorated_allow),
            "incentives": float(base_inc),
            "bonus": float(base_bonus),
            "other_earnings": float(prorated_other),
            "gross_salary": float(gross),
            "pf_deduction": float(pf_ded),
            "esi_deduction": float(esi_ded),
            "pt_deduction": float(pt_ded),
            "tds_deduction": float(tds_ded),
            "other_deductions": float(other_ded),
            "deductions": float(total_ded),
            "adjustment": float(adj_amt),
            "net_salary": float(net),
            "status": existing_rec.status if existing_rec else "DRAFT",
            "payment_date": existing_rec.payment_date.isoformat() if (existing_rec and existing_rec.payment_date) else None,
            "payment_mode": existing_rec.payment_mode if existing_rec else "BANK_TRANSFER",
            "reference_number": existing_rec.reference_number if existing_rec else "",
        })

    return rows


@transaction.atomic
def process_monthly_payroll(*, company_id, month, actor, unmarked_paid_override=None):
    """Compute and upsert PayrollRun + PayrollRecords in DB for company_id and month."""
    company = Company.objects.get(pk=company_id)
    settings_obj = get_company_settings(company_id)

    run, _ = PayrollRun.objects.get_or_create(company=company, month=month)
    if run.status == "PAID":
        raise ValidationError(f"Payroll for {month} is already PAID and cannot be re-processed.")

    rows = compute_payroll_preview(company_id, month, unmarked_paid_override=unmarked_paid_override)

    total_gross = Decimal("0.00")
    total_ded = Decimal("0.00")
    total_net = Decimal("0.00")
    records = []

    for r in rows:
        existing = PayrollRecord.objects.filter(company=company, user_id=r["user"], month=month).first()
        # Preserve PAID status on individual already-paid records
        rec_status = "PAID" if (existing and existing.status == "PAID") else "PROCESSED"

        rec, _ = PayrollRecord.objects.update_or_create(
            company=company,
            user_id=r["user"],
            month=month,
            defaults={
                "payroll_run": run,
                "basic": _round2(r["basic"]),
                "allowances": _round2(r["allowances"]),
                "incentives": _round2(r["incentives"]),
                "bonus": _round2(r["bonus"]),
                "other_earnings": _round2(r["other_earnings"]),
                "overtime_hours": _round2(r["overtime_hours"]),
                "overtime_pay": _round2(r["overtime_pay"]),
                "pf_deduction": _round2(r["pf_deduction"]),
                "esi_deduction": _round2(r["esi_deduction"]),
                "pt_deduction": _round2(r["pt_deduction"]),
                "tds_deduction": _round2(r["tds_deduction"]),
                "other_deductions": _round2(r["other_deductions"]),
                "deductions": _round2(r["deductions"]),
                "adjustment": _round2(r["adjustment"]),
                "gross_salary": _round2(r["gross_salary"]),
                "net_salary": _round2(r["net_salary"]),
                "present_days": _round1(r["present_days"]),
                "half_days": _round1(r["half_days"]),
                "late_days": _round1(r["late_days"]),
                "early_exit_days": _round1(r["early_exit_days"]),
                "absent_days": _round1(r["absent_days"]),
                "paid_leave_days": _round1(r["paid_leave_days"]),
                "unpaid_leave_days": _round1(r["unpaid_leave_days"]),
                "holiday_days": _round1(r["holiday_days"]),
                "weekly_off_days": _round1(r["weekly_off_days"]),
                "unmarked_days": _round1(r["unmarked_days"]),
                "payable_days": _round1(r["payable_days"]),
                "total_working_days": _round1(r["basis_days"]),
                "status": rec_status,
            },
        )
        total_gross += rec.gross_salary
        total_ded += rec.deductions
        total_net += rec.net_salary
        records.append(rec)

    run.status = "PROCESSED"
    run.processed_by = actor
    run.processed_at = timezone.now()
    run.total_gross = total_gross
    run.total_deductions = total_ded
    run.total_net = total_net
    run.employee_count = len(records)
    run.settings_snapshot = {
        "working_days_basis": settings_obj.working_days_basis,
        "unmarked_day_paid": settings_obj.unmarked_day_paid if unmarked_paid_override is None else bool(unmarked_paid_override),
        "pf_enabled": settings_obj.pf_enabled,
        "pf_employee_rate": float(settings_obj.pf_employee_rate),
        "pf_wage_cap": float(settings_obj.pf_wage_cap),
        "esi_enabled": settings_obj.esi_enabled,
        "esi_employee_rate": float(settings_obj.esi_employee_rate),
        "esi_gross_limit": float(settings_obj.esi_gross_limit),
        "pt_enabled": settings_obj.pt_enabled,
        "pt_slab_threshold": float(settings_obj.pt_slab_threshold),
        "pt_amount": float(settings_obj.pt_amount),
    }
    run.save()

    audit_record(
        actor=actor,
        action="hrms.payroll.processed",
        target_type="PayrollRun",
        target_id=run.id,
        company=company,
        after={"month": month, "status": "PROCESSED", "count": len(records), "total_net": str(total_net)},
    )
    return run, records
