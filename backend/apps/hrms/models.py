from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils import timezone

from apps.companies.models import Company


class Department(models.Model):
    """Department under a company, or shared if company is null."""

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="departments",
    )
    name = models.CharField(max_length=150)
    code = models.CharField(max_length=50, blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Designation(models.Model):
    """Designation/Job Title, optionally scoped to a Department and Company."""

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="designations",
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="designations",
    )
    name = models.CharField(max_length=150)
    code = models.CharField(max_length=50, blank=True)
    level = models.CharField(max_length=50, blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Shift(models.Model):
    """Work shift with timings, break, grace period, overtime threshold, and weekly offs."""

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="shifts",
    )
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, blank=True)
    start_time = models.TimeField()
    end_time = models.TimeField()
    break_minutes = models.IntegerField(default=60)
    grace_period_mins = models.IntegerField(default=15)
    half_day_hours = models.DecimalField(max_digits=4, decimal_places=2, default=4.0)
    full_day_hours = models.DecimalField(max_digits=4, decimal_places=2, default=8.0)
    overtime_after_hours = models.DecimalField(max_digits=4, decimal_places=2, default=8.0)
    is_overnight = models.BooleanField(default=False)
    weekly_off = models.CharField(max_length=100, default="Sunday", blank=True)
    working_days = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["start_time", "name"]

    def __str__(self):
        return f"{self.name} ({self.start_time.strftime('%H:%M')} - {self.end_time.strftime('%H:%M')})"


class EmployeeShiftAssignment(models.Model):
    """Date-effective shift assignment history per employee and company."""

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name="shift_assignments",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="shift_assignments",
    )
    shift = models.ForeignKey(
        Shift,
        on_delete=models.CASCADE,
        related_name="assignments",
    )
    effective_from = models.DateField()
    effective_to = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_shift_assignments",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-effective_from", "-id"]
        indexes = [
            models.Index(fields=["company", "user", "effective_from"]),
        ]

    def __str__(self):
        return f"{self.user.username} -> {self.shift.name} from {self.effective_from}"


class Holiday(models.Model):
    """Company-specific or shared holiday."""

    TYPE_CHOICES = [
        ("NATIONAL", "National Holiday"),
        ("FESTIVAL", "Festival"),
        ("OPTIONAL", "Optional / Restricted"),
        ("COMPANY", "Company Holiday"),
    ]

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="holidays",
    )
    name = models.CharField(max_length=150)
    date = models.DateField()
    holiday_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default="NATIONAL")
    description = models.TextField(blank=True)
    is_optional = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["date"]
        constraints = [
            models.UniqueConstraint(
                fields=["company", "date"],
                condition=Q(company__isnull=False),
                name="unique_company_holiday_date",
            )
        ]

    def save(self, *args, **kwargs):
        if self.holiday_type == "OPTIONAL":
            self.is_optional = True
        elif self.is_optional and self.holiday_type == "NATIONAL":
            self.holiday_type = "OPTIONAL"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.date})"


class LeaveType(models.Model):
    """Leave policy category: CASUAL, SICK, EARNED, MATERNITY, LOP, etc."""

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="leave_types",
    )
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50)
    days_allowed = models.DecimalField(max_digits=5, decimal_places=1, default=12.0)
    is_paid = models.BooleanField(default=True)
    is_carry_forward = models.BooleanField(default=False)
    max_carry_forward_days = models.DecimalField(max_digits=5, decimal_places=1, default=0.0)
    encashable = models.BooleanField(default=False)
    accrual_per_month = models.DecimalField(max_digits=4, decimal_places=2, default=0.0)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.code})"


class EmployeeProfile(models.Model):
    """Comprehensive employee details linked to standard User."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="employee_profile",
    )
    gender = models.CharField(max_length=20, blank=True, default="MALE")
    dob = models.DateField(null=True, blank=True)
    exit_date = models.DateField(null=True, blank=True)
    employment_type = models.CharField(max_length=50, blank=True, default="FULL_TIME")
    reporting_manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reportees",
    )
    shift = models.ForeignKey(
        Shift,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="employees",
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="employees",
    )
    designation = models.ForeignKey(
        Designation,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="employees",
    )
    emergency_contact_name = models.CharField(max_length=100, blank=True)
    emergency_contact_relation = models.CharField(max_length=50, blank=True)
    emergency_contact_phone = models.CharField(max_length=30, blank=True)
    bank_name = models.CharField(max_length=100, blank=True)
    bank_account_number = models.CharField(max_length=50, blank=True)
    bank_ifsc = models.CharField(max_length=20, blank=True)
    monthly_salary = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    pan = models.CharField(max_length=20, blank=True)
    uan = models.CharField(max_length=20, blank=True)
    aadhaar = models.CharField(max_length=20, blank=True)
    photo_url = models.TextField(blank=True)
    documents = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Profile of {self.user.username}"


class AttendanceRecord(models.Model):
    """Daily attendance punch and status for an employee scoped to a company."""

    STATUS_CHOICES = [
        ("PRESENT", "Present"),
        ("ABSENT", "Absent"),
        ("HALF_DAY", "Half Day"),
        ("LATE", "Late"),
        ("EARLY_EXIT", "Early Exit"),
        ("LEAVE", "On Leave"),
        ("HOLIDAY", "Holiday"),
        ("WEEKLY_OFF", "Weekly Off"),
        ("WFH", "Work From Home"),
        ("MISSING_PUNCH", "Missing Punch"),
    ]

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name="attendance_records",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="attendance_records",
    )
    date = models.DateField()
    check_in = models.DateTimeField(null=True, blank=True)
    check_out = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PRESENT")
    working_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    overtime_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    is_late = models.BooleanField(default=False)
    is_early_exit = models.BooleanField(default=False)
    shift = models.ForeignKey(
        Shift,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    notes = models.TextField(blank=True)
    is_manual = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "user__username"]
        constraints = [
            models.UniqueConstraint(
                fields=["company", "user", "date"],
                name="unique_company_user_attendance_date",
            )
        ]
        indexes = [
            models.Index(fields=["company", "date"]),
            models.Index(fields=["company", "user", "date"]),
        ]

    def __str__(self):
        return f"{self.company_id}:{self.user.username} - {self.date}: {self.status}"


class AttendanceRegularization(models.Model):
    """Correction request for missed or inaccurate check-in/out."""

    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
    ]

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name="attendance_regularizations",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="attendance_regularizations",
    )
    date = models.DateField()
    check_in = models.TimeField(null=True, blank=True)
    check_out = models.TimeField(null=True, blank=True)
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PENDING")
    actioned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="decided_regularizations",
    )
    actioned_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-created_at"]

    def __str__(self):
        return f"Regularization {self.user.username} on {self.date} ({self.status})"


class LeaveRequest(models.Model):
    """Leave application submitted by an employee."""

    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
        ("CANCELLED", "Cancelled"),
    ]

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name="leave_requests",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="leave_requests",
    )
    leave_type = models.ForeignKey(
        LeaveType,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="requests",
    )
    from_date = models.DateField()
    to_date = models.DateField()
    days = models.DecimalField(max_digits=5, decimal_places=1, default=1.0)
    is_half_day = models.BooleanField(default=False)
    half_day_session = models.CharField(max_length=20, blank=True, default="")
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PENDING")
    actioned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="decided_leaves",
    )
    actioned_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-from_date", "-created_at"]
        indexes = [
            models.Index(fields=["company", "user", "status"]),
        ]

    def __str__(self):
        return f"{self.user.username} Leave {self.from_date} to {self.to_date} ({self.status})"


class LeaveBalanceLedger(models.Model):
    """Append-only leave balance ledger tracking opening, accruals, deductions, and restorations."""

    ENTRY_TYPES = [
        ("OPENING", "Opening Balance"),
        ("ACCRUAL", "Monthly Accrual"),
        ("DEDUCTION", "Leave Approved Deduction"),
        ("RESTORATION", "Leave Cancelled/Rejected Restoration"),
        ("CARRY_FORWARD", "Carry Forward"),
        ("ENCASHMENT", "Encashment"),
        ("ADJUSTMENT", "Manual Adjustment"),
    ]

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name="leave_balance_ledger",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="leave_balance_ledger",
    )
    leave_type = models.ForeignKey(
        LeaveType,
        on_delete=models.CASCADE,
        related_name="ledger_entries",
    )
    year = models.IntegerField()
    entry_type = models.CharField(max_length=20, choices=ENTRY_TYPES)
    days = models.DecimalField(max_digits=6, decimal_places=1)  # positive adds, negative deducts
    leave_request = models.ForeignKey(
        LeaveRequest,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ledger_entries",
    )
    remarks = models.TextField(blank=True)
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="leave_ledger_actions",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        indexes = [
            models.Index(fields=["company", "user", "leave_type", "year"]),
        ]

    def __str__(self):
        return f"{self.company_id}:{self.user.username} {self.leave_type.code} {self.year} {self.entry_type} {self.days}"


class HrmsCompanySettings(models.Model):
    """Per-company configurable HRMS, leave, attendance, and statutory payroll rules."""

    BASIS_CHOICES = [
        ("CALENDAR_DAYS", "Calendar Days in Month"),
        ("FIXED_26", "Fixed 26 Working Days"),
        ("FIXED_30", "Fixed 30 Days"),
    ]

    company = models.OneToOneField(
        Company,
        on_delete=models.CASCADE,
        related_name="hrms_settings",
    )
    # Leave & Holiday Policy
    sandwich_rule = models.BooleanField(default=False)
    optional_holiday_quota = models.IntegerField(default=2)

    # Attendance & Overtime Rules
    working_days_basis = models.CharField(max_length=20, choices=BASIS_CHOICES, default="CALENDAR_DAYS")
    unmarked_day_paid = models.BooleanField(default=False)
    overtime_multiplier = models.DecimalField(max_digits=4, decimal_places=2, default=1.50)
    late_deduction_after_count = models.IntegerField(default=0)  # 0 = disabled
    late_deduction_days = models.DecimalField(max_digits=4, decimal_places=2, default=0.50)

    # Statutory Payroll Config
    pf_enabled = models.BooleanField(default=True)
    pf_employee_rate = models.DecimalField(max_digits=5, decimal_places=2, default=12.00)
    pf_employer_rate = models.DecimalField(max_digits=5, decimal_places=2, default=12.00)
    pf_wage_cap = models.DecimalField(max_digits=10, decimal_places=2, default=15000.00)

    esi_enabled = models.BooleanField(default=True)
    esi_employee_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0.75)
    esi_employer_rate = models.DecimalField(max_digits=5, decimal_places=2, default=3.25)
    esi_gross_limit = models.DecimalField(max_digits=10, decimal_places=2, default=21000.00)

    pt_enabled = models.BooleanField(default=True)
    pt_slab_threshold = models.DecimalField(max_digits=10, decimal_places=2, default=12000.00)
    pt_amount = models.DecimalField(max_digits=8, decimal_places=2, default=200.00)

    tds_enabled = models.BooleanField(default=False)
    tds_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"HRMS Settings for {self.company.code}"


class SalaryStructure(models.Model):
    """Salary breakdown and CTC structure for an employee."""

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name="salary_structures",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="salary_structures",
    )
    effective_from = models.DateField(default=timezone.now)
    basic = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    allowances = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    incentives = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    bonus = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    other = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    deductions = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    pf_deduction = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    esi_deduction = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    tax_deduction = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    net_salary = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    note = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-effective_from", "-id"]

    def __str__(self):
        return f"Salary of {self.user.username} from {self.effective_from} (Basic: {self.basic})"

    def save(self, *args, **kwargs):
        gross = (
            (self.basic or 0)
            + (self.allowances or 0)
            + (self.incentives or 0)
            + (self.bonus or 0)
            + (self.other or 0)
        )
        total_deductions = (
            (self.deductions or 0)
            + (self.pf_deduction or 0)
            + (self.esi_deduction or 0)
            + (self.tax_deduction or 0)
        )
        self.net_salary = max(gross - total_deductions, 0)
        super().save(*args, **kwargs)


class PayrollRun(models.Model):
    """Company-scoped monthly payroll lifecycle & lock state."""

    STATUS_CHOICES = [
        ("DRAFT", "Draft"),
        ("PROCESSED", "Processed"),
        ("APPROVED", "Approved"),
        ("PAID", "Paid"),
    ]

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name="payroll_runs",
    )
    month = models.CharField(max_length=7)  # YYYY-MM
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="DRAFT")
    processed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="processed_payroll_runs",
    )
    processed_at = models.DateTimeField(null=True, blank=True)
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approved_payroll_runs",
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    paid_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="paid_payroll_runs",
    )
    paid_at = models.DateTimeField(null=True, blank=True)
    total_gross = models.DecimalField(max_digits=14, decimal_places=2, default=0.0)
    total_deductions = models.DecimalField(max_digits=14, decimal_places=2, default=0.0)
    total_net = models.DecimalField(max_digits=14, decimal_places=2, default=0.0)
    employee_count = models.IntegerField(default=0)
    settings_snapshot = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-month"]
        constraints = [
            models.UniqueConstraint(
                fields=["company", "month"],
                name="unique_company_payroll_run_month",
            )
        ]

    @property
    def is_locked(self):
        return self.status in ("PROCESSED", "APPROVED", "PAID")

    def __str__(self):
        return f"PayrollRun {self.company_id} {self.month} ({self.status})"


class PayrollAdjustment(models.Model):
    """Per-company, per-employee monthly payroll adjustment."""

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name="payroll_adjustments",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="payroll_adjustments",
    )
    month = models.CharField(max_length=7)
    amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    note = models.TextField(blank=True)
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="updated_payroll_adjustments",
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["company", "user", "month"],
                name="unique_company_user_payroll_adj_month",
            )
        ]


class PayrollRecord(models.Model):
    """Monthly calculated payroll and payment state."""

    STATUS_CHOICES = [
        ("DRAFT", "Draft"),
        ("PROCESSED", "Processed"),
        ("APPROVED", "Approved"),
        ("PAID", "Paid"),
    ]

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name="payroll_records",
    )
    payroll_run = models.ForeignKey(
        PayrollRun,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="records",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="payroll_records",
    )
    month = models.CharField(max_length=7)  # YYYY-MM
    basic = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    allowances = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    incentives = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    bonus = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    other_earnings = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    overtime_hours = models.DecimalField(max_digits=6, decimal_places=2, default=0.0)
    overtime_pay = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    deductions = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    pf_deduction = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    esi_deduction = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    pt_deduction = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    tds_deduction = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    other_deductions = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    adjustment = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    gross_salary = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    net_salary = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    present_days = models.DecimalField(max_digits=5, decimal_places=1, default=0.0)
    half_days = models.DecimalField(max_digits=5, decimal_places=1, default=0.0)
    late_days = models.DecimalField(max_digits=5, decimal_places=1, default=0.0)
    early_exit_days = models.DecimalField(max_digits=5, decimal_places=1, default=0.0)
    absent_days = models.DecimalField(max_digits=5, decimal_places=1, default=0.0)
    paid_leave_days = models.DecimalField(max_digits=5, decimal_places=1, default=0.0)
    unpaid_leave_days = models.DecimalField(max_digits=5, decimal_places=1, default=0.0)
    holiday_days = models.DecimalField(max_digits=5, decimal_places=1, default=0.0)
    weekly_off_days = models.DecimalField(max_digits=5, decimal_places=1, default=0.0)
    unmarked_days = models.DecimalField(max_digits=5, decimal_places=1, default=0.0)
    payable_days = models.DecimalField(max_digits=5, decimal_places=1, default=0.0)
    total_working_days = models.DecimalField(max_digits=5, decimal_places=1, default=30.0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="DRAFT")
    payment_date = models.DateField(null=True, blank=True)
    payment_mode = models.CharField(max_length=50, blank=True, default="BANK_TRANSFER")
    reference_number = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-month", "user__username"]
        constraints = [
            models.UniqueConstraint(
                fields=["company", "user", "month"],
                name="unique_company_user_payroll_month",
            )
        ]

    def __str__(self):
        return f"Payroll {self.user.username} {self.month} ({self.status}: Net {self.net_salary})"
