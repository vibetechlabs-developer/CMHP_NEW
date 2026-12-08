from django.contrib.auth import get_user_model
from rest_framework import serializers

from apps.audit.models import AuditLog
from apps.hrms.models import (
    AttendanceRecord,
    AttendanceRegularization,
    Department,
    Designation,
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


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = [
            "id",
            "company",
            "name",
            "code",
            "description",
            "is_active",
            "created_at",
            "updated_at",
        ]


class DesignationSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True)

    class Meta:
        model = Designation
        fields = [
            "id",
            "company",
            "department",
            "department_name",
            "name",
            "code",
            "level",
            "description",
            "is_active",
            "created_at",
            "updated_at",
        ]


class ShiftSerializer(serializers.ModelSerializer):
    start_time = serializers.TimeField(format="%H:%M")
    end_time = serializers.TimeField(format="%H:%M")
    grace_minutes = serializers.IntegerField(source="grace_period_mins", required=False)

    class Meta:
        model = Shift
        fields = [
            "id",
            "company",
            "name",
            "code",
            "start_time",
            "end_time",
            "break_minutes",
            "grace_period_mins",
            "grace_minutes",
            "half_day_hours",
            "full_day_hours",
            "overtime_after_hours",
            "is_overnight",
            "weekly_off",
            "working_days",
            "is_active",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):
        if "grace_period_mins" not in attrs and "grace_minutes" in self.initial_data:
            try:
                attrs["grace_period_mins"] = int(self.initial_data["grace_minutes"])
            except (TypeError, ValueError):
                pass
        return attrs


class EmployeeShiftAssignmentSerializer(serializers.ModelSerializer):
    employee_name = serializers.SerializerMethodField()
    shift_name = serializers.CharField(source="shift.name", read_only=True)

    class Meta:
        model = EmployeeShiftAssignment
        fields = [
            "id",
            "company",
            "user",
            "employee_name",
            "shift",
            "shift_name",
            "effective_from",
            "effective_to",
            "notes",
            "created_by",
            "created_at",
        ]
        read_only_fields = ["company", "created_by"]

    def get_employee_name(self, obj):
        name = f"{obj.user.first_name} {obj.user.last_name}".strip()
        return name or obj.user.username


class HolidaySerializer(serializers.ModelSerializer):
    type = serializers.CharField(source="holiday_type", required=False)

    class Meta:
        model = Holiday
        fields = [
            "id",
            "company",
            "name",
            "date",
            "holiday_type",
            "type",
            "description",
            "is_optional",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):
        ht = attrs.get("holiday_type")
        if ht:
            attrs["is_optional"] = ht == "OPTIONAL"
        elif attrs.get("is_optional"):
            attrs["holiday_type"] = "OPTIONAL"
        return attrs


class LeaveTypeSerializer(serializers.ModelSerializer):
    max_days_per_year = serializers.DecimalField(
        source="days_allowed", max_digits=5, decimal_places=1, required=False
    )
    paid = serializers.BooleanField(source="is_paid", required=False)
    carry_forward = serializers.BooleanField(source="is_carry_forward", required=False)

    class Meta:
        model = LeaveType
        fields = [
            "id",
            "company",
            "name",
            "code",
            "days_allowed",
            "max_days_per_year",
            "is_paid",
            "paid",
            "is_carry_forward",
            "carry_forward",
            "max_carry_forward_days",
            "encashable",
            "accrual_per_month",
            "description",
            "is_active",
            "created_at",
            "updated_at",
        ]


class LeaveBalanceLedgerSerializer(serializers.ModelSerializer):
    employee_name = serializers.SerializerMethodField()
    leave_type_name = serializers.CharField(source="leave_type.name", read_only=True)
    leave_type_code = serializers.CharField(source="leave_type.code", read_only=True)
    actor_name = serializers.SerializerMethodField()

    class Meta:
        model = LeaveBalanceLedger
        fields = [
            "id",
            "company",
            "user",
            "employee_name",
            "leave_type",
            "leave_type_name",
            "leave_type_code",
            "year",
            "entry_type",
            "days",
            "leave_request",
            "remarks",
            "actor",
            "actor_name",
            "created_at",
        ]

    def get_employee_name(self, obj):
        name = f"{obj.user.first_name} {obj.user.last_name}".strip()
        return name or obj.user.username

    def get_actor_name(self, obj):
        if not obj.actor:
            return None
        name = f"{obj.actor.first_name} {obj.actor.last_name}".strip()
        return name or obj.actor.username


class HrmsCompanySettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = HrmsCompanySettings
        fields = [
            "id",
            "company",
            "sandwich_rule",
            "optional_holiday_quota",
            "working_days_basis",
            "unmarked_day_paid",
            "overtime_multiplier",
            "late_deduction_after_count",
            "late_deduction_days",
            "pf_enabled",
            "pf_employee_rate",
            "pf_employer_rate",
            "pf_wage_cap",
            "esi_enabled",
            "esi_employee_rate",
            "esi_employer_rate",
            "esi_gross_limit",
            "pt_enabled",
            "pt_slab_threshold",
            "pt_amount",
            "tds_enabled",
            "tds_rate",
            "updated_at",
        ]
        read_only_fields = ["company"]


class AttendanceRecordSerializer(serializers.ModelSerializer):
    employee_name = serializers.SerializerMethodField()
    employee_code = serializers.CharField(source="user.employee_id", read_only=True)
    department_name = serializers.CharField(source="user.department", read_only=True)
    shift_name = serializers.CharField(source="shift.name", read_only=True)

    class Meta:
        model = AttendanceRecord
        fields = [
            "id",
            "company",
            "user",
            "employee_name",
            "employee_code",
            "department_name",
            "date",
            "check_in",
            "check_out",
            "status",
            "working_hours",
            "overtime_hours",
            "is_late",
            "is_early_exit",
            "shift",
            "shift_name",
            "notes",
            "is_manual",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["company"]

    def get_employee_name(self, obj):
        name = f"{obj.user.first_name} {obj.user.last_name}".strip()
        return name or obj.user.username


class AttendanceRegularizationSerializer(serializers.ModelSerializer):
    employee_name = serializers.SerializerMethodField()
    employee_code = serializers.CharField(source="user.employee_id", read_only=True)
    actioned_by_name = serializers.SerializerMethodField()

    class Meta:
        model = AttendanceRegularization
        fields = [
            "id",
            "company",
            "user",
            "employee_name",
            "employee_code",
            "date",
            "check_in",
            "check_out",
            "reason",
            "status",
            "actioned_by",
            "actioned_by_name",
            "actioned_at",
            "rejection_reason",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["company", "user", "status", "actioned_by", "actioned_at"]

    def get_employee_name(self, obj):
        name = f"{obj.user.first_name} {obj.user.last_name}".strip()
        return name or obj.user.username

    def get_actioned_by_name(self, obj):
        if not obj.actioned_by:
            return None
        name = f"{obj.actioned_by.first_name} {obj.actioned_by.last_name}".strip()
        return name or obj.actioned_by.username


class LeaveRequestSerializer(serializers.ModelSerializer):
    employee_name = serializers.SerializerMethodField()
    employee_code = serializers.CharField(source="user.employee_id", read_only=True)
    leave_type_name = serializers.CharField(source="leave_type.name", read_only=True)
    leave_type_code = serializers.CharField(source="leave_type.code", read_only=True)
    is_paid = serializers.BooleanField(source="leave_type.is_paid", read_only=True)
    actioned_by_name = serializers.SerializerMethodField()

    class Meta:
        model = LeaveRequest
        fields = [
            "id",
            "company",
            "user",
            "employee_name",
            "employee_code",
            "leave_type",
            "leave_type_name",
            "leave_type_code",
            "is_paid",
            "from_date",
            "to_date",
            "days",
            "is_half_day",
            "half_day_session",
            "reason",
            "status",
            "actioned_by",
            "actioned_by_name",
            "actioned_at",
            "rejection_reason",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["company", "user", "status", "actioned_by", "actioned_at"]

    def get_employee_name(self, obj):
        name = f"{obj.user.first_name} {obj.user.last_name}".strip()
        return name or obj.user.username

    def get_actioned_by_name(self, obj):
        if not obj.actioned_by:
            return None
        name = f"{obj.actioned_by.first_name} {obj.actioned_by.last_name}".strip()
        return name or obj.actioned_by.username


class SalaryStructureSerializer(serializers.ModelSerializer):
    employee_name = serializers.SerializerMethodField()
    employee_code = serializers.CharField(source="user.employee_id", read_only=True)

    class Meta:
        model = SalaryStructure
        fields = [
            "id",
            "company",
            "user",
            "employee_name",
            "employee_code",
            "effective_from",
            "basic",
            "allowances",
            "incentives",
            "bonus",
            "other",
            "deductions",
            "pf_deduction",
            "esi_deduction",
            "tax_deduction",
            "net_salary",
            "note",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["company"]

    def get_employee_name(self, obj):
        name = f"{obj.user.first_name} {obj.user.last_name}".strip()
        return name or obj.user.username


class PayrollRunSerializer(serializers.ModelSerializer):
    processed_by_name = serializers.SerializerMethodField()
    approved_by_name = serializers.SerializerMethodField()
    paid_by_name = serializers.SerializerMethodField()

    class Meta:
        model = PayrollRun
        fields = [
            "id",
            "company",
            "month",
            "status",
            "processed_by",
            "processed_by_name",
            "processed_at",
            "approved_by",
            "approved_by_name",
            "approved_at",
            "paid_by",
            "paid_by_name",
            "paid_at",
            "total_gross",
            "total_deductions",
            "total_net",
            "employee_count",
            "settings_snapshot",
            "created_at",
            "updated_at",
        ]

    def _name(self, u):
        if not u:
            return None
        return f"{u.first_name} {u.last_name}".strip() or u.username

    def get_processed_by_name(self, obj):
        return self._name(obj.processed_by)

    def get_approved_by_name(self, obj):
        return self._name(obj.approved_by)

    def get_paid_by_name(self, obj):
        return self._name(obj.paid_by)


class PayrollAdjustmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = PayrollAdjustment
        fields = ["id", "company", "user", "month", "amount", "note", "updated_by", "updated_at"]
        read_only_fields = ["company", "updated_by"]


class PayrollRecordSerializer(serializers.ModelSerializer):
    employee_name = serializers.SerializerMethodField()
    employee_code = serializers.CharField(source="user.employee_id", read_only=True)
    department_name = serializers.CharField(source="user.department", read_only=True)
    designation_name = serializers.CharField(source="user.designation", read_only=True)
    pan = serializers.CharField(source="user.employee_profile.pan", read_only=True, default="")
    bank_name = serializers.CharField(source="user.employee_profile.bank_name", read_only=True, default="")
    bank_account_number = serializers.CharField(
        source="user.employee_profile.bank_account_number", read_only=True, default=""
    )
    bank_ifsc = serializers.CharField(source="user.employee_profile.bank_ifsc", read_only=True, default="")
    joining_date = serializers.DateField(source="user.joining_date", read_only=True)

    class Meta:
        model = PayrollRecord
        fields = [
            "id",
            "company",
            "payroll_run",
            "user",
            "employee_name",
            "employee_code",
            "department_name",
            "designation_name",
            "pan",
            "bank_name",
            "bank_account_number",
            "bank_ifsc",
            "joining_date",
            "month",
            "basic",
            "allowances",
            "incentives",
            "bonus",
            "other_earnings",
            "overtime_hours",
            "overtime_pay",
            "deductions",
            "pf_deduction",
            "esi_deduction",
            "pt_deduction",
            "tds_deduction",
            "other_deductions",
            "adjustment",
            "gross_salary",
            "net_salary",
            "present_days",
            "half_days",
            "late_days",
            "early_exit_days",
            "absent_days",
            "paid_leave_days",
            "unpaid_leave_days",
            "holiday_days",
            "weekly_off_days",
            "unmarked_days",
            "payable_days",
            "total_working_days",
            "status",
            "payment_date",
            "payment_mode",
            "reference_number",
            "notes",
            "created_at",
            "updated_at",
        ]

    def get_employee_name(self, obj):
        name = f"{obj.user.first_name} {obj.user.last_name}".strip()
        return name or obj.user.username


class EmployeeSerializer(serializers.ModelSerializer):
    """Rich Employee representation combining User + EmployeeProfile."""

    gender = serializers.CharField(source="employee_profile.gender", required=False, allow_blank=True, default="MALE")
    dob = serializers.DateField(source="employee_profile.dob", required=False, allow_null=True)
    exit_date = serializers.DateField(source="employee_profile.exit_date", required=False, allow_null=True)
    employment_type = serializers.CharField(
        source="employee_profile.employment_type", required=False, allow_blank=True, default="FULL_TIME"
    )
    reporting_manager = serializers.PrimaryKeyRelatedField(
        source="employee_profile.reporting_manager",
        queryset=User.objects.all(),
        required=False,
        allow_null=True,
    )
    reporting_manager_name = serializers.SerializerMethodField()
    shift = serializers.PrimaryKeyRelatedField(
        source="employee_profile.shift",
        queryset=Shift.objects.all(),
        required=False,
        allow_null=True,
    )
    shift_name = serializers.SerializerMethodField()
    shift_details = serializers.SerializerMethodField()
    department_id = serializers.IntegerField(source="employee_profile.department_id", read_only=True)
    designation_id = serializers.IntegerField(source="employee_profile.designation_id", read_only=True)
    emergency_contact_name = serializers.CharField(
        source="employee_profile.emergency_contact_name", required=False, allow_blank=True, default=""
    )
    emergency_contact_relation = serializers.CharField(
        source="employee_profile.emergency_contact_relation", required=False, allow_blank=True, default=""
    )
    emergency_contact_phone = serializers.CharField(
        source="employee_profile.emergency_contact_phone", required=False, allow_blank=True, default=""
    )
    bank_name = serializers.CharField(
        source="employee_profile.bank_name", required=False, allow_blank=True, default=""
    )
    bank_account_number = serializers.CharField(
        source="employee_profile.bank_account_number", required=False, allow_blank=True, default=""
    )
    bank_ifsc = serializers.CharField(
        source="employee_profile.bank_ifsc", required=False, allow_blank=True, default=""
    )
    monthly_salary = serializers.DecimalField(
        source="employee_profile.monthly_salary", max_digits=12, decimal_places=2, required=False, allow_null=True
    )
    pan = serializers.CharField(source="employee_profile.pan", required=False, allow_blank=True, default="")
    uan = serializers.CharField(source="employee_profile.uan", required=False, allow_blank=True, default="")
    aadhaar = serializers.CharField(source="employee_profile.aadhaar", required=False, allow_blank=True, default="")
    photo_url = serializers.CharField(source="employee_profile.photo_url", required=False, allow_blank=True, default="")
    documents = serializers.JSONField(source="employee_profile.documents", required=False, default=list)

    primary_company = serializers.SerializerMethodField()
    companies = serializers.SerializerMethodField()
    role = serializers.SerializerMethodField()
    role_label = serializers.SerializerMethodField()
    display_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "first_name",
            "last_name",
            "display_name",
            "email",
            "phone",
            "employee_id",
            "department",
            "department_id",
            "designation",
            "designation_id",
            "joining_date",
            "exit_date",
            "employment_status",
            "is_active",
            "primary_company",
            "companies",
            "role",
            "role_label",
            "gender",
            "dob",
            "employment_type",
            "reporting_manager",
            "reporting_manager_name",
            "shift",
            "shift_name",
            "shift_details",
            "emergency_contact_name",
            "emergency_contact_relation",
            "emergency_contact_phone",
            "bank_name",
            "bank_account_number",
            "bank_ifsc",
            "monthly_salary",
            "pan",
            "uan",
            "aadhaar",
            "photo_url",
            "documents",
        ]

    def get_display_name(self, obj):
        name = f"{obj.first_name} {obj.last_name}".strip()
        return name or obj.username

    def get_shift_name(self, obj):
        profile = getattr(obj, "employee_profile", None)
        return profile.shift.name if profile and profile.shift else None

    def get_shift_details(self, obj):
        profile = getattr(obj, "employee_profile", None)
        if not profile or not profile.shift:
            return None
        s = profile.shift
        return {
            "id": s.id,
            "name": s.name,
            "start_time": s.start_time.strftime("%H:%M"),
            "end_time": s.end_time.strftime("%H:%M"),
            "break_minutes": s.break_minutes,
            "grace_period_mins": s.grace_period_mins,
            "half_day_hours": float(s.half_day_hours),
            "full_day_hours": float(s.full_day_hours),
            "overtime_after_hours": float(s.overtime_after_hours),
            "is_overnight": s.is_overnight,
            "weekly_off": s.weekly_off,
        }

    def get_reporting_manager_name(self, obj):
        profile = getattr(obj, "employee_profile", None)
        if profile and profile.reporting_manager:
            mgr = profile.reporting_manager
            name = f"{mgr.first_name} {mgr.last_name}".strip()
            return name or mgr.username
        return None

    def get_primary_company(self, obj):
        cid = self.context.get("company_id")
        if cid and obj.company_memberships.filter(company_id=cid, is_active=True).exists():
            return int(cid)
        first_m = obj.company_memberships.filter(is_active=True).first()
        return first_m.company_id if first_m else None

    def get_companies(self, obj):
        return list(obj.company_memberships.filter(is_active=True).values_list("company_id", flat=True))

    def get_role(self, obj):
        if obj.is_superuser:
            return "ADMIN"
        if getattr(obj, "role", ""):
            return obj.role
        cid = self.context.get("company_id")
        qs = obj.company_memberships.filter(is_active=True)
        if cid:
            qs = qs.filter(company_id=cid)
        first_m = qs.first() or obj.company_memberships.filter(is_active=True).first()
        if first_m:
            r = first_m.role_assignments.filter(is_active=True).first()
            if r and r.role:
                return r.role.code
        return ""

    def get_role_label(self, obj):
        from apps.permissions.page_registry import ROLE_LABELS

        code = self.get_role(obj)
        if code in ROLE_LABELS:
            return ROLE_LABELS[code]
        legacy_map = {
            "SUPER_ADMIN": "Admin",
            "MANAGEMENT": "General Manager",
            "HR_ADMINISTRATOR": "HR",
            "HR_MANAGER": "HR",
            "STORES_MANAGER": "Store Manager",
        }
        return legacy_map.get(code, code or "User")


class EmployeeDirectorySerializer(serializers.ModelSerializer):
    """Non-sensitive directory view for non-HR/self-service users (hides KYC/bank/salary)."""

    display_name = serializers.SerializerMethodField()
    shift_name = serializers.SerializerMethodField()
    shift = serializers.IntegerField(source="employee_profile.shift_id", read_only=True)
    primary_company = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "first_name",
            "last_name",
            "display_name",
            "employee_id",
            "department",
            "designation",
            "joining_date",
            "employment_status",
            "is_active",
            "primary_company",
            "shift",
            "shift_name",
        ]

    def get_display_name(self, obj):
        name = f"{obj.first_name} {obj.last_name}".strip()
        return name or obj.username

    def get_shift_name(self, obj):
        profile = getattr(obj, "employee_profile", None)
        return profile.shift.name if profile and profile.shift else None

    def get_primary_company(self, obj):
        cid = self.context.get("company_id")
        if cid and obj.company_memberships.filter(company_id=cid, is_active=True).exists():
            return int(cid)
        first_m = obj.company_memberships.filter(is_active=True).first()
        return first_m.company_id if first_m else None


class HrmsAuditLogSerializer(serializers.ModelSerializer):
    user = serializers.SerializerMethodField()
    company_name = serializers.SerializerMethodField()
    module = serializers.SerializerMethodField()
    entity_type = serializers.CharField(source="target_type", read_only=True)
    entity_id = serializers.SerializerMethodField()
    timestamp = serializers.DateTimeField(source="created_at", read_only=True)
    description = serializers.SerializerMethodField()

    class Meta:
        model = AuditLog
        fields = [
            "id",
            "timestamp",
            "created_at",
            "user",
            "company",
            "company_name",
            "module",
            "entity_type",
            "entity_id",
            "action",
            "before",
            "after",
            "description",
        ]

    def get_user(self, obj):
        u = obj.actor
        return {
            "id": u.id,
            "username": u.username,
            "name": f"{u.first_name} {u.last_name}".strip() or u.username,
        }

    def get_company_name(self, obj):
        if obj.company:
            return obj.company.display_name or obj.company.legal_name or obj.company.code
        return "System"

    def get_module(self, obj):
        return "HRMS"

    def get_entity_id(self, obj):
        return str(obj.target_id)

    def get_description(self, obj):
        return f"{obj.action} on {obj.target_type} #{obj.target_id}"
