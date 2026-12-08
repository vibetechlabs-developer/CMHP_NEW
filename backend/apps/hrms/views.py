from datetime import date, datetime
from decimal import Decimal
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import exceptions, generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.models import AuditLog
from apps.audit.services import record as audit_record
from apps.companies.models import Company, CompanyMembership
from apps.companies.services import active_companies_for_user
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
from apps.hrms.serializers import (
    AttendanceRecordSerializer,
    AttendanceRegularizationSerializer,
    DepartmentSerializer,
    DesignationSerializer,
    EmployeeDirectorySerializer,
    EmployeeSerializer,
    EmployeeShiftAssignmentSerializer,
    HolidaySerializer,
    HrmsAuditLogSerializer,
    HrmsCompanySettingsSerializer,
    LeaveBalanceLedgerSerializer,
    LeaveRequestSerializer,
    LeaveTypeSerializer,
    PayrollAdjustmentSerializer,
    PayrollRecordSerializer,
    PayrollRunSerializer,
    SalaryStructureSerializer,
    ShiftSerializer,
)
from apps.hrms.services import (
    calculate_leave_days,
    cancel_leave_request,
    compute_attendance_metrics,
    compute_payroll_preview,
    decide_leave_request,
    do_check_in,
    do_check_out,
    get_company_settings,
    get_dashboard_summary,
    get_leave_balances,
    is_payroll_locked,
    process_monthly_payroll,
)
from apps.permissions.models import CompanyRole, MembershipRole
from apps.permissions.page_registry import ROLE_CODES, map_legacy_role
from apps.permissions.services import seed_user_page_access, user_has_page_access

User = get_user_model()


def _has_page_view(user, *page_keys):
    if user.is_superuser:
        return True
    if not getattr(user, "page_access_configured", False):
        return False
    return any(user_has_page_access(user, k, edit=False) for k in page_keys)


def _has_page_edit(user, *page_keys):
    if user.is_superuser:
        return True
    if not getattr(user, "page_access_configured", False):
        return False
    return any(user_has_page_access(user, k, edit=True) for k in page_keys)


def _require_page_view(user, *page_keys, message="You do not have permission to view this HRMS resource."):
    if not _has_page_view(user, *page_keys):
        raise exceptions.PermissionDenied(message)


def _require_page_edit(user, *page_keys, message="You do not have permission for this HRMS action."):
    if not _has_page_edit(user, *page_keys):
        raise exceptions.PermissionDenied(message)


def _is_unconfigured_legacy_user(user):
    return bool(user and user.is_authenticated and not user.is_superuser and not getattr(user, "page_access_configured", False))


def _get_company_for_hrms(request, company_id):
    """Ensure the user has access to this company."""
    user = request.user
    if user.is_superuser:
        company = Company.objects.filter(pk=company_id, is_active=True).first()
    else:
        company = active_companies_for_user(user).filter(pk=company_id).first()

    if company is None:
        raise exceptions.NotFound("Company not found or access denied.")
    return company


def _safe_str(val):
    return str(val).strip() if val is not None else ""


# ==============================================================================
# MY PROFILE & DASHBOARD SUMMARY
# ==============================================================================

class MyHrmsProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, company_id):
        _get_company_for_hrms(request, company_id)
        if not _is_unconfigured_legacy_user(request.user):
            _require_page_view(
                request.user,
                "self_service",
                "attendance",
                "leave",
                "holidays_shifts",
                "employees",
                "hr_dashboard",
                "payroll",
            )
        serializer = EmployeeSerializer(request.user, context={"company_id": company_id})
        return Response(serializer.data)


class DashboardSummaryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, company_id):
        _get_company_for_hrms(request, company_id)
        if not _is_unconfigured_legacy_user(request.user):
            _require_page_view(request.user, "hr_dashboard")
        summary = get_dashboard_summary(company_id)
        return Response(summary)


# ==============================================================================
# EMPLOYEES
# ==============================================================================

class EmployeeListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, company_id):
        _get_company_for_hrms(request, company_id)
        legacy = _is_unconfigured_legacy_user(request.user)
        if not legacy:
            can_list = (
                _has_page_view(request.user, "employees", "hr_dashboard", "payroll", "hr_reports_audit")
                or _has_page_edit(request.user, "attendance", "leave", "holidays_shifts")
            )
            if not can_list:
                raise exceptions.PermissionDenied("You do not have permission to view the employees directory.")

        qs = (
            User.objects.filter(
                company_memberships__company_id=company_id,
                company_memberships__is_active=True,
            )
            .distinct()
            .select_related(
                "employee_profile",
                "employee_profile__shift",
                "employee_profile__department",
                "employee_profile__designation",
                "employee_profile__reporting_manager",
            )
            .order_by("username")
        )
        if request.query_params.get("active_only") == "true":
            qs = qs.filter(is_active=True)

        is_hr = (
            request.user.is_superuser
            or _has_page_view(request.user, "employees", "payroll", "hr_reports_audit")
        )
        if is_hr:
            serializer = EmployeeSerializer(qs, many=True, context={"company_id": company_id})
        else:
            serializer = EmployeeDirectorySerializer(qs, many=True, context={"company_id": company_id})
        return Response(serializer.data)

    @transaction.atomic
    def post(self, request, company_id):
        company = _get_company_for_hrms(request, company_id)
        _require_page_edit(request.user, "employees", message="Only HR or Admin can create employees.")
        data = request.data.copy()

        username = _safe_str(data.get("username"))
        email = _safe_str(data.get("email"))
        first_name = _safe_str(data.get("first_name"))
        if not username or not email or not first_name:
            raise exceptions.ValidationError({"detail": "Username, First Name, and Email are required."})

        if User.objects.filter(username__iexact=username).exists():
            raise exceptions.ValidationError({"username": "Username already exists."})
        if User.objects.filter(email__iexact=email).exists():
            raise exceptions.ValidationError({"email": "Email already exists."})

        emp_code = _safe_str(data.get("employee_id"))
        if emp_code and User.objects.filter(
            company_memberships__company=company,
            company_memberships__is_active=True,
            employee_id__iexact=emp_code,
        ).exists():
            raise exceptions.ValidationError({"employee_id": f"Employee ID '{emp_code}' already exists in this company."})

        # Resolve Department FK & name
        raw_dept = data.get("department")
        dept_obj = None
        dept_name = ""
        if raw_dept is not None and str(raw_dept).strip() != "":
            if str(raw_dept).isdigit():
                dept_obj = Department.objects.filter(
                    Q(company=company) | Q(company__isnull=True),
                    id=int(raw_dept),
                ).first()
                dept_name = dept_obj.name if dept_obj else ""
            else:
                dept_name = str(raw_dept).strip()
                dept_obj = Department.objects.filter(
                    Q(company=company) | Q(company__isnull=True),
                    name__iexact=dept_name,
                ).first()

        # Resolve Designation FK & name
        raw_desig = data.get("designation")
        desig_obj = None
        desig_name = ""
        if raw_desig is not None and str(raw_desig).strip() != "":
            if str(raw_desig).isdigit():
                desig_obj = Designation.objects.filter(
                    Q(company=company) | Q(company__isnull=True),
                    id=int(raw_desig),
                ).first()
                desig_name = desig_obj.name if desig_obj else ""
            else:
                desig_name = str(raw_desig).strip()
                desig_obj = Designation.objects.filter(
                    Q(company=company) | Q(company__isnull=True),
                    name__iexact=desig_name,
                ).first()

        user = User(
            username=username,
            email=email,
            first_name=first_name,
            last_name=_safe_str(data.get("last_name")),
            phone=_safe_str(data.get("phone")),
            employee_id=emp_code,
            department=dept_name,
            designation=desig_name,
            joining_date=data.get("joining_date") or None,
            employment_status=(_safe_str(data.get("employment_status")) or "active").lower(),
            is_active=True,
        )
        raw_role = _safe_str(data.get("role"))
        mapped_role = raw_role.upper() if raw_role.upper() in ROLE_CODES else (map_legacy_role(raw_role) if raw_role else "")
        if mapped_role and mapped_role in ROLE_CODES:
            user.role = mapped_role
        password = _safe_str(data.get("password")) or "Employee@123"
        user.set_password(password)
        user.save()

        seed_user_page_access(user, role_code=user.role or None, actor=request.user)

        membership, _ = company.memberships.get_or_create(user=user, defaults={"is_active": True})
        role_code = raw_role or "EMPLOYEE"
        role_obj = CompanyRole.objects.filter(company=company, code=role_code, is_active=True).first()
        if role_obj:
            MembershipRole.objects.get_or_create(membership=membership, role=role_obj, defaults={"is_active": True})

        monthly_salary = data.get("monthly_salary")
        if monthly_salary is not None and str(monthly_salary).strip() != "":
            try:
                monthly_salary = Decimal(str(monthly_salary))
            except Exception:
                monthly_salary = None
        else:
            monthly_salary = None

        shift_id = data.get("shift")
        shift_obj = Shift.objects.filter(Q(company=company) | Q(company__isnull=True), id=shift_id).first() if shift_id else None

        rep_mgr_id = data.get("reporting_manager")
        rep_mgr_obj = User.objects.filter(id=rep_mgr_id).first() if rep_mgr_id else None

        EmployeeProfile.objects.create(
            user=user,
            gender=_safe_str(data.get("gender")) or "MALE",
            dob=data.get("dob") or None,
            exit_date=data.get("exit_date") or None,
            employment_type=_safe_str(data.get("employment_type")) or "FULL_TIME",
            reporting_manager=rep_mgr_obj,
            shift=shift_obj,
            department=dept_obj,
            designation=desig_obj,
            emergency_contact_name=_safe_str(data.get("emergency_contact_name")),
            emergency_contact_relation=_safe_str(data.get("emergency_contact_relation")),
            emergency_contact_phone=_safe_str(data.get("emergency_contact_phone")),
            bank_name=_safe_str(data.get("bank_name")),
            bank_account_number=_safe_str(data.get("bank_account_number")),
            bank_ifsc=_safe_str(data.get("bank_ifsc")),
            monthly_salary=monthly_salary,
            pan=_safe_str(data.get("pan")),
            uan=_safe_str(data.get("uan")),
            aadhaar=_safe_str(data.get("aadhaar")),
            photo_url=_safe_str(data.get("photo_url")),
            documents=data.get("documents") or [],
        )

        if shift_obj:
            EmployeeShiftAssignment.objects.create(
                company=company,
                user=user,
                shift=shift_obj,
                effective_from=user.joining_date or timezone.localdate(),
                notes="Initial shift on employee creation.",
                created_by=request.user,
            )

        if monthly_salary and monthly_salary > 0:
            SalaryStructure.objects.create(
                company=company,
                user=user,
                effective_from=user.joining_date or timezone.localdate(),
                basic=monthly_salary,
                allowances=Decimal("0.00"),
                deductions=Decimal("0.00"),
                note="Auto-generated on employee creation.",
            )

        audit_record(
            actor=request.user,
            action="hrms.employee.created",
            target_type="User",
            target_id=user.id,
            company=company,
            after={"username": user.username, "employee_id": user.employee_id, "department": user.department},
        )

        serializer = EmployeeSerializer(user, context={"company_id": company_id})
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class EmployeeDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, company_id, user_id):
        _get_company_for_hrms(request, company_id)
        user = get_object_or_404(
            User.objects.filter(company_memberships__company_id=company_id, company_memberships__is_active=True).distinct(),
            id=user_id,
        )
        if not _is_unconfigured_legacy_user(request.user):
            if request.user.id != user.id:
                _require_page_view(request.user, "employees", "hr_reports_audit", "payroll")
            else:
                _require_page_view(request.user, "employees", "self_service", "attendance", "leave", "holidays_shifts", "payroll")
        is_hr = request.user.is_superuser or _has_page_view(request.user, "employees", "hr_reports_audit", "payroll")
        if not is_hr and request.user.id != user.id:
            serializer = EmployeeDirectorySerializer(user, context={"company_id": company_id})
        else:
            serializer = EmployeeSerializer(user, context={"company_id": company_id})
        return Response(serializer.data)

    @transaction.atomic
    def patch(self, request, company_id, user_id):
        company = _get_company_for_hrms(request, company_id)
        _require_page_edit(request.user, "employees", message="Only HR or Admin can edit employees.")
        user = get_object_or_404(
            User.objects.filter(company_memberships__company_id=company_id, company_memberships__is_active=True).distinct(),
            id=user_id,
        )
        data = request.data
        before_snap = {"department": user.department, "designation": user.designation, "employment_status": user.employment_status}

        for field in ["first_name", "last_name", "email", "phone", "employee_id"]:
            if field in data:
                setattr(user, field, _safe_str(data[field]))

        if "employee_id" in data and user.employee_id:
            if User.objects.filter(
                company_memberships__company=company,
                company_memberships__is_active=True,
                employee_id__iexact=user.employee_id,
            ).exclude(id=user.id).exists():
                raise exceptions.ValidationError({"employee_id": f"Employee ID '{user.employee_id}' already exists in this company."})

        profile, _ = EmployeeProfile.objects.get_or_create(user=user)

        if "department" in data:
            raw_dept = data["department"]
            if raw_dept is None or str(raw_dept).strip() == "":
                user.department = ""
                profile.department = None
            elif str(raw_dept).isdigit():
                dept_obj = Department.objects.filter(Q(company=company) | Q(company__isnull=True), id=int(raw_dept)).first()
                profile.department = dept_obj
                user.department = dept_obj.name if dept_obj else ""
            else:
                user.department = str(raw_dept).strip()
                profile.department = Department.objects.filter(
                    Q(company=company) | Q(company__isnull=True), name__iexact=user.department
                ).first()

        if "designation" in data:
            raw_desig = data["designation"]
            if raw_desig is None or str(raw_desig).strip() == "":
                user.designation = ""
                profile.designation = None
            elif str(raw_desig).isdigit():
                desig_obj = Designation.objects.filter(Q(company=company) | Q(company__isnull=True), id=int(raw_desig)).first()
                profile.designation = desig_obj
                user.designation = desig_obj.name if desig_obj else ""
            else:
                user.designation = str(raw_desig).strip()
                profile.designation = Designation.objects.filter(
                    Q(company=company) | Q(company__isnull=True), name__iexact=user.designation
                ).first()

        if "joining_date" in data:
            user.joining_date = data["joining_date"] or None
        if "employment_status" in data:
            user.employment_status = (_safe_str(data["employment_status"]) or "active").lower()
        if "is_active" in data:
            user.is_active = bool(data["is_active"])
        user.save()

        if "role" in data and data["role"]:
            membership = company.memberships.filter(user=user, is_active=True).first()
            role_obj = CompanyRole.objects.filter(company=company, code=_safe_str(data["role"]), is_active=True).first()
            if membership and role_obj:
                MembershipRole.objects.filter(membership=membership).update(is_active=False)
                mr, created = MembershipRole.objects.get_or_create(membership=membership, role=role_obj, defaults={"is_active": True})
                if not created and not mr.is_active:
                    mr.is_active = True
                    mr.save(update_fields=["is_active"])

        for pfield in [
            "gender",
            "employment_type",
            "emergency_contact_name",
            "emergency_contact_relation",
            "emergency_contact_phone",
            "bank_name",
            "bank_account_number",
            "bank_ifsc",
            "pan",
            "uan",
            "aadhaar",
            "photo_url",
        ]:
            if pfield in data:
                setattr(profile, pfield, _safe_str(data[pfield]) or (getattr(profile, pfield) if pfield in ("gender", "employment_type") and data[pfield] == "" else ""))

        if "dob" in data:
            profile.dob = data["dob"] or None
        if "exit_date" in data:
            profile.exit_date = data["exit_date"] or None
        if "documents" in data:
            profile.documents = data["documents"] or []
        if "reporting_manager" in data:
            mgr_id = data["reporting_manager"]
            profile.reporting_manager = User.objects.filter(id=mgr_id).first() if mgr_id else None

        if "shift" in data:
            shift_id = data["shift"]
            new_shift = Shift.objects.filter(Q(company=company) | Q(company__isnull=True), id=shift_id).first() if shift_id else None
            if new_shift and profile.shift_id != new_shift.id:
                eff_from = data.get("shift_effective_from") or timezone.localdate()
                if isinstance(eff_from, str):
                    eff_from = date.fromisoformat(eff_from)
                # Close previous open assignment before eff_from
                prev = (
                    EmployeeShiftAssignment.objects.filter(company=company, user=user, effective_to__isnull=True)
                    .order_by("-effective_from")
                    .first()
                )
                if prev and prev.effective_from < eff_from:
                    prev.effective_to = eff_from - timezone.timedelta(days=1)
                    prev.save(update_fields=["effective_to"])
                EmployeeShiftAssignment.objects.create(
                    company=company,
                    user=user,
                    shift=new_shift,
                    effective_from=eff_from,
                    notes="Shift updated via employee profile.",
                    created_by=request.user,
                )
            profile.shift = new_shift

        if "monthly_salary" in data:
            raw_sal = data["monthly_salary"]
            if raw_sal is not None and str(raw_sal).strip() != "":
                profile.monthly_salary = Decimal(str(raw_sal))
                latest_salary = SalaryStructure.objects.filter(company=company, user=user, is_active=True).order_by("-effective_from", "-id").first()
                if latest_salary:
                    latest_salary.basic = profile.monthly_salary
                    latest_salary.save()
                else:
                    SalaryStructure.objects.create(
                        company=company,
                        user=user,
                        basic=profile.monthly_salary,
                        effective_from=user.joining_date or timezone.localdate(),
                        note="Updated from employee edit.",
                    )
            else:
                profile.monthly_salary = None

        profile.save()

        audit_record(
            actor=request.user,
            action="hrms.employee.updated",
            target_type="User",
            target_id=user.id,
            company=company,
            before=before_snap,
            after={"department": user.department, "designation": user.designation, "employment_status": user.employment_status},
        )

        serializer = EmployeeSerializer(user, context={"company_id": company_id})
        return Response(serializer.data)

    @transaction.atomic
    def delete(self, request, company_id, user_id):
        company = _get_company_for_hrms(request, company_id)
        _require_page_edit(request.user, "employees", message="Only HR or Admin can archive employees.")
        user = get_object_or_404(
            User.objects.filter(company_memberships__company_id=company_id).distinct(),
            id=user_id,
        )
        user.is_active = False
        user.save(update_fields=["is_active"])
        audit_record(
            actor=request.user,
            action="hrms.employee.archived",
            target_type="User",
            target_id=user.id,
            company=company,
            before={"is_active": True},
            after={"is_active": False},
        )
        return Response({"status": "deactivated", "id": user_id})


class EmployeeActivateView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, company_id, user_id):
        company = _get_company_for_hrms(request, company_id)
        _require_page_edit(request.user, "employees")
        user = get_object_or_404(User.objects.filter(company_memberships__company_id=company_id).distinct(), id=user_id)
        user.is_active = True
        user.save(update_fields=["is_active"])
        audit_record(
            actor=request.user,
            action="hrms.employee.activated",
            target_type="User",
            target_id=user.id,
            company=company,
            after={"is_active": True},
        )
        return Response({"status": "activated", "id": user_id})


class EmployeeDeactivateView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, company_id, user_id):
        company = _get_company_for_hrms(request, company_id)
        _require_page_edit(request.user, "employees")
        user = get_object_or_404(User.objects.filter(company_memberships__company_id=company_id).distinct(), id=user_id)
        user.is_active = False
        user.save(update_fields=["is_active"])
        audit_record(
            actor=request.user,
            action="hrms.employee.deactivated",
            target_type="User",
            target_id=user.id,
            company=company,
            after={"is_active": False},
        )
        return Response({"status": "deactivated", "id": user_id})


# ==============================================================================
# DEPARTMENTS & DESIGNATIONS
# ==============================================================================

class DepartmentListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = DepartmentSerializer

    def get_queryset(self):
        company_id = self.kwargs["company_id"]
        _get_company_for_hrms(self.request, company_id)
        if self.request.method not in ("GET", "HEAD", "OPTIONS"):
            _require_page_edit(self.request.user, "designations", "user_management")
        elif not _is_unconfigured_legacy_user(self.request.user):
            _require_page_view(
                self.request.user,
                "user_management",
                "designations",
                "employees",
                "hr_dashboard",
                "attendance",
                "leave",
                "holidays_shifts",
                "payroll",
                "hr_reports_audit",
                "self_service",
            )
        return Department.objects.filter(Q(company_id=company_id) | Q(company__isnull=True)).order_by("name")

    @transaction.atomic
    def perform_create(self, serializer):
        company_id = self.kwargs["company_id"]
        company = _get_company_for_hrms(self.request, company_id)
        _require_page_edit(self.request.user, "designations", "user_management")
        obj = serializer.save(company=company)
        audit_record(actor=self.request.user, action="hrms.department.created", target_type="Department", target_id=obj.id, company=company, after={"name": obj.name})


class DepartmentDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = DepartmentSerializer

    def get_queryset(self):
        company_id = self.kwargs["company_id"]
        _get_company_for_hrms(self.request, company_id)
        if self.request.method not in ("GET", "HEAD", "OPTIONS"):
            _require_page_edit(self.request.user, "designations", "user_management")
        elif not _is_unconfigured_legacy_user(self.request.user):
            _require_page_view(
                self.request.user,
                "user_management",
                "designations",
                "employees",
                "hr_dashboard",
                "attendance",
                "leave",
                "holidays_shifts",
                "payroll",
                "hr_reports_audit",
                "self_service",
            )
        return Department.objects.filter(Q(company_id=company_id) | Q(company__isnull=True))

    def perform_update(self, serializer):
        company_id = self.kwargs["company_id"]
        _get_company_for_hrms(self.request, company_id)
        _require_page_edit(self.request.user, "designations", "user_management")
        serializer.save()

    def perform_destroy(self, instance):
        company_id = self.kwargs["company_id"]
        _get_company_for_hrms(self.request, company_id)
        _require_page_edit(self.request.user, "designations", "user_management")
        instance.delete()


class DesignationListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = DesignationSerializer

    def get_queryset(self):
        company_id = self.kwargs["company_id"]
        _get_company_for_hrms(self.request, company_id)
        if self.request.method not in ("GET", "HEAD", "OPTIONS"):
            _require_page_edit(self.request.user, "designations")
        elif not _is_unconfigured_legacy_user(self.request.user):
            _require_page_view(self.request.user, "designations", "employees", "hr_dashboard", "hr_reports_audit", "self_service")
        return Designation.objects.filter(Q(company_id=company_id) | Q(company__isnull=True)).select_related("department").order_by("name")

    @transaction.atomic
    def perform_create(self, serializer):
        company_id = self.kwargs["company_id"]
        company = _get_company_for_hrms(self.request, company_id)
        _require_page_edit(self.request.user, "designations")
        obj = serializer.save(company=company)
        audit_record(actor=self.request.user, action="hrms.designation.created", target_type="Designation", target_id=obj.id, company=company, after={"name": obj.name, "code": obj.code})


class DesignationDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = DesignationSerializer

    def get_queryset(self):
        company_id = self.kwargs["company_id"]
        _get_company_for_hrms(self.request, company_id)
        if self.request.method not in ("GET", "HEAD", "OPTIONS"):
            _require_page_edit(self.request.user, "designations")
        elif not _is_unconfigured_legacy_user(self.request.user):
            _require_page_view(self.request.user, "designations", "employees", "hr_dashboard", "hr_reports_audit", "self_service")
        return Designation.objects.filter(Q(company_id=company_id) | Q(company__isnull=True))

    @transaction.atomic
    def perform_update(self, serializer):
        company_id = self.kwargs["company_id"]
        company = _get_company_for_hrms(self.request, company_id)
        _require_page_edit(self.request.user, "designations")
        obj = serializer.save()
        audit_record(actor=self.request.user, action="hrms.designation.updated", target_type="Designation", target_id=obj.id, company=company, after={"name": obj.name, "is_active": obj.is_active})

    @transaction.atomic
    def perform_destroy(self, instance):
        company_id = self.kwargs["company_id"]
        company = _get_company_for_hrms(self.request, company_id)
        _require_page_edit(self.request.user, "designations")
        did = instance.id
        dname = instance.name
        instance.delete()
        audit_record(actor=self.request.user, action="hrms.designation.deleted", target_type="Designation", target_id=did, company=company, before={"name": dname})


# ==============================================================================
# SHIFTS & SHIFT ASSIGNMENTS
# ==============================================================================

class ShiftListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ShiftSerializer

    def get_queryset(self):
        company_id = self.kwargs["company_id"]
        _get_company_for_hrms(self.request, company_id)
        if self.request.method not in ("GET", "HEAD", "OPTIONS"):
            _require_page_edit(self.request.user, "holidays_shifts")
        elif not _is_unconfigured_legacy_user(self.request.user):
            _require_page_view(self.request.user, "holidays_shifts", "attendance", "leave", "employees", "hr_dashboard", "self_service")
        return Shift.objects.filter(Q(company_id=company_id) | Q(company__isnull=True)).order_by("start_time")

    @transaction.atomic
    def perform_create(self, serializer):
        company_id = self.kwargs["company_id"]
        company = _get_company_for_hrms(self.request, company_id)
        _require_page_edit(self.request.user, "holidays_shifts")
        obj = serializer.save(company=company)
        audit_record(actor=self.request.user, action="hrms.shift.created", target_type="Shift", target_id=obj.id, company=company, after={"name": obj.name, "grace_period_mins": obj.grace_period_mins})


class ShiftDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ShiftSerializer

    def get_queryset(self):
        company_id = self.kwargs["company_id"]
        _get_company_for_hrms(self.request, company_id)
        if self.request.method not in ("GET", "HEAD", "OPTIONS"):
            _require_page_edit(self.request.user, "holidays_shifts")
        elif not _is_unconfigured_legacy_user(self.request.user):
            _require_page_view(self.request.user, "holidays_shifts", "attendance", "leave", "employees", "hr_dashboard", "self_service")
        return Shift.objects.filter(Q(company_id=company_id) | Q(company__isnull=True))

    @transaction.atomic
    def perform_update(self, serializer):
        company_id = self.kwargs["company_id"]
        company = _get_company_for_hrms(self.request, company_id)
        _require_page_edit(self.request.user, "holidays_shifts")
        obj = serializer.save()
        audit_record(actor=self.request.user, action="hrms.shift.updated", target_type="Shift", target_id=obj.id, company=company, after={"name": obj.name, "grace_period_mins": obj.grace_period_mins, "is_active": obj.is_active})

    @transaction.atomic
    def perform_destroy(self, instance):
        company_id = self.kwargs["company_id"]
        company = _get_company_for_hrms(self.request, company_id)
        _require_page_edit(self.request.user, "holidays_shifts")
        sid, sname = instance.id, instance.name
        instance.delete()
        audit_record(actor=self.request.user, action="hrms.shift.deleted", target_type="Shift", target_id=sid, company=company, before={"name": sname})


class ShiftAssignmentListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = EmployeeShiftAssignmentSerializer

    def get_queryset(self):
        company_id = self.kwargs["company_id"]
        _get_company_for_hrms(self.request, company_id)
        qs = EmployeeShiftAssignment.objects.filter(company_id=company_id).select_related("user", "shift")
        if not _is_unconfigured_legacy_user(self.request.user):
            _require_page_view(self.request.user, "holidays_shifts", "employees", "attendance", "self_service")
            can_view_all = _has_page_edit(self.request.user, "holidays_shifts", "employees") or _has_page_view(self.request.user, "employees", "hr_dashboard")
            if not can_view_all:
                qs = qs.filter(user=self.request.user)
                return qs
        uid = self.request.query_params.get("user")
        if uid:
            qs = qs.filter(user_id=uid)
        return qs

    @transaction.atomic
    def perform_create(self, serializer):
        company_id = self.kwargs["company_id"]
        company = _get_company_for_hrms(self.request, company_id)
        _require_page_edit(self.request.user, "holidays_shifts")
        user_obj = serializer.validated_data["user"]
        eff_from = serializer.validated_data["effective_from"]
        prev = EmployeeShiftAssignment.objects.filter(company=company, user=user_obj, effective_to__isnull=True).order_by("-effective_from").first()
        if prev and prev.effective_from < eff_from:
            prev.effective_to = eff_from - timezone.timedelta(days=1)
            prev.save(update_fields=["effective_to"])
        obj = serializer.save(company=company, created_by=self.request.user)
        # Update current profile shift if effective_from <= today
        if eff_from <= timezone.localdate():
            profile, _ = EmployeeProfile.objects.get_or_create(user=user_obj)
            profile.shift = obj.shift
            profile.save(update_fields=["shift"])
        audit_record(actor=self.request.user, action="hrms.shift.assigned", target_type="EmployeeShiftAssignment", target_id=obj.id, company=company, after={"user": user_obj.id, "shift": obj.shift.name, "effective_from": eff_from.isoformat()})


class BulkShiftAssignView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, company_id):
        company = _get_company_for_hrms(request, company_id)
        _require_page_edit(request.user, "holidays_shifts")
        shift_id = request.data.get("shift")
        user_ids = request.data.get("user_ids") or []
        eff_from_raw = request.data.get("effective_from") or timezone.localdate().isoformat()
        eff_from = date.fromisoformat(str(eff_from_raw))
        shift = get_object_or_404(Shift, Q(company=company) | Q(company__isnull=True), id=shift_id)

        updated = 0
        for uid in user_ids:
            u = User.objects.filter(id=uid, company_memberships__company=company, company_memberships__is_active=True).first()
            if not u:
                continue
            prev = EmployeeShiftAssignment.objects.filter(company=company, user=u, effective_to__isnull=True).order_by("-effective_from").first()
            if prev and prev.effective_from < eff_from:
                prev.effective_to = eff_from - timezone.timedelta(days=1)
                prev.save(update_fields=["effective_to"])
            EmployeeShiftAssignment.objects.create(
                company=company, user=u, shift=shift, effective_from=eff_from, notes="Bulk shift assignment", created_by=request.user
            )
            if eff_from <= timezone.localdate():
                profile, _ = EmployeeProfile.objects.get_or_create(user=u)
                profile.shift = shift
                profile.save(update_fields=["shift"])
            updated += 1
        return Response({"updated": updated, "shift": shift.name})


# ==============================================================================
# HOLIDAYS
# ==============================================================================

class HolidayListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = HolidaySerializer

    def get_queryset(self):
        company_id = self.kwargs["company_id"]
        _get_company_for_hrms(self.request, company_id)
        if self.request.method not in ("GET", "HEAD", "OPTIONS"):
            _require_page_edit(self.request.user, "holidays_shifts")
        elif not _is_unconfigured_legacy_user(self.request.user):
            _require_page_view(self.request.user, "holidays_shifts", "attendance", "leave", "self_service", "hr_dashboard")
        return Holiday.objects.filter(Q(company_id=company_id) | Q(company__isnull=True)).order_by("date")

    @transaction.atomic
    def perform_create(self, serializer):
        company_id = self.kwargs["company_id"]
        company = _get_company_for_hrms(self.request, company_id)
        _require_page_edit(self.request.user, "holidays_shifts")
        h_date = serializer.validated_data.get("date")
        if Holiday.objects.filter(company=company, date=h_date).exists():
            raise exceptions.ValidationError({"date": f"A holiday already exists on {h_date} for this company."})
        try:
            obj = serializer.save(company=company)
        except IntegrityError:
            raise exceptions.ValidationError({"date": f"A holiday already exists on {h_date} for this company."})
        audit_record(actor=self.request.user, action="hrms.holiday.created", target_type="Holiday", target_id=obj.id, company=company, after={"name": obj.name, "date": obj.date.isoformat(), "type": obj.holiday_type})


class HolidayDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = HolidaySerializer

    def get_queryset(self):
        company_id = self.kwargs["company_id"]
        _get_company_for_hrms(self.request, company_id)
        if self.request.method not in ("GET", "HEAD", "OPTIONS"):
            _require_page_edit(self.request.user, "holidays_shifts")
        elif not _is_unconfigured_legacy_user(self.request.user):
            _require_page_view(self.request.user, "holidays_shifts", "attendance", "leave", "self_service", "hr_dashboard")
        return Holiday.objects.filter(Q(company_id=company_id) | Q(company__isnull=True))

    @transaction.atomic
    def perform_update(self, serializer):
        company_id = self.kwargs["company_id"]
        company = _get_company_for_hrms(self.request, company_id)
        _require_page_edit(self.request.user, "holidays_shifts")
        h_date = serializer.validated_data.get("date", serializer.instance.date)
        if Holiday.objects.filter(company=company, date=h_date).exclude(id=serializer.instance.id).exists():
            raise exceptions.ValidationError({"date": f"A holiday already exists on {h_date} for this company."})
        obj = serializer.save()
        audit_record(actor=self.request.user, action="hrms.holiday.updated", target_type="Holiday", target_id=obj.id, company=company, after={"name": obj.name, "date": obj.date.isoformat(), "type": obj.holiday_type})

    @transaction.atomic
    def perform_destroy(self, instance):
        company_id = self.kwargs["company_id"]
        company = _get_company_for_hrms(self.request, company_id)
        _require_page_edit(self.request.user, "holidays_shifts")
        hid, hname = instance.id, instance.name
        instance.delete()
        audit_record(actor=self.request.user, action="hrms.holiday.deleted", target_type="Holiday", target_id=hid, company=company, before={"name": hname})


# ==============================================================================
# LEAVE TYPES & BALANCES
# ==============================================================================

class LeaveTypeListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = LeaveTypeSerializer

    def get_queryset(self):
        company_id = self.kwargs["company_id"]
        _get_company_for_hrms(self.request, company_id)
        if not _is_unconfigured_legacy_user(self.request.user):
            _require_page_view(self.request.user, "leave", "holidays_shifts", "designations", "self_service", "hr_dashboard")
        return LeaveType.objects.filter(Q(company_id=company_id) | Q(company__isnull=True)).order_by("name")

    @transaction.atomic
    def perform_create(self, serializer):
        company_id = self.kwargs["company_id"]
        company = _get_company_for_hrms(self.request, company_id)
        _require_page_edit(self.request.user, "leave", "holidays_shifts")
        obj = serializer.save(company=company)
        audit_record(actor=self.request.user, action="hrms.leave_type.created", target_type="LeaveType", target_id=obj.id, company=company, after={"name": obj.name, "code": obj.code, "is_paid": obj.is_paid, "days_allowed": str(obj.days_allowed)})


class LeaveTypeDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = LeaveTypeSerializer

    def get_queryset(self):
        company_id = self.kwargs["company_id"]
        _get_company_for_hrms(self.request, company_id)
        if self.request.method not in ("GET", "HEAD", "OPTIONS"):
            _require_page_edit(self.request.user, "leave", "holidays_shifts")
        elif not _is_unconfigured_legacy_user(self.request.user):
            _require_page_view(self.request.user, "leave", "holidays_shifts", "designations", "self_service", "hr_dashboard")
        return LeaveType.objects.filter(Q(company_id=company_id) | Q(company__isnull=True))

    @transaction.atomic
    def perform_update(self, serializer):
        company_id = self.kwargs["company_id"]
        company = _get_company_for_hrms(self.request, company_id)
        _require_page_edit(self.request.user, "leave", "holidays_shifts")
        obj = serializer.save()
        audit_record(actor=self.request.user, action="hrms.leave_type.updated", target_type="LeaveType", target_id=obj.id, company=company, after={"name": obj.name, "is_active": obj.is_active})

    @transaction.atomic
    def perform_destroy(self, instance):
        company_id = self.kwargs["company_id"]
        company = _get_company_for_hrms(self.request, company_id)
        _require_page_edit(self.request.user, "leave", "holidays_shifts")
        lid, lname = instance.id, instance.name
        instance.delete()
        audit_record(actor=self.request.user, action="hrms.leave_type.deleted", target_type="LeaveType", target_id=lid, company=company, before={"name": lname})


class LeaveBalanceListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, company_id):
        _get_company_for_hrms(request, company_id)
        year = int(request.query_params.get("year") or timezone.localdate().year)
        target_uid = request.query_params.get("user") or request.user.id
        if not _is_unconfigured_legacy_user(request.user):
            _require_page_view(request.user, "leave", "self_service", "hr_dashboard")
        can_view_others = request.user.is_superuser or _has_page_edit(request.user, "leave") or _has_page_view(request.user, "hr_reports_audit", "employees")
        if not can_view_others and int(target_uid) != request.user.id:
            raise exceptions.PermissionDenied("You can only view your own leave balances.")
        target_user = get_object_or_404(User, id=target_uid)
        balances = get_leave_balances(company_id, target_user, year)
        ledger = LeaveBalanceLedger.objects.filter(company_id=company_id, user=target_user, year=year).select_related("leave_type", "actor")[:50]
        return Response({
            "user": target_user.id,
            "year": year,
            "balances": balances,
            "ledger": LeaveBalanceLedgerSerializer(ledger, many=True).data,
        })


class LeaveBalanceAdjustView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, company_id):
        company = _get_company_for_hrms(request, company_id)
        _require_page_edit(request.user, "leave")
        user_obj = get_object_or_404(User, id=request.data.get("user"))
        lt = get_object_or_404(LeaveType, id=request.data.get("leave_type"))
        year = int(request.data.get("year") or timezone.localdate().year)
        days = Decimal(str(request.data.get("days") or 0))
        entry_type = request.data.get("entry_type") or "ADJUSTMENT"
        remarks = _safe_str(request.data.get("remarks"))
        entry = LeaveBalanceLedger.objects.create(
            company=company,
            user=user_obj,
            leave_type=lt,
            year=year,
            entry_type=entry_type,
            days=days,
            remarks=remarks,
            actor=request.user,
        )
        audit_record(actor=request.user, action="hrms.leave_balance.adjusted", target_type="LeaveBalanceLedger", target_id=entry.id, company=company, after={"user": user_obj.id, "leave_type": lt.code, "days": str(days), "entry_type": entry_type})
        return Response(LeaveBalanceLedgerSerializer(entry).data, status=status.HTTP_201_CREATED)


# ==============================================================================
# ATTENDANCE & REGULARIZATIONS
# ==============================================================================

class AttendanceListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = AttendanceRecordSerializer

    def get_queryset(self):
        company_id = self.kwargs["company_id"]
        _get_company_for_hrms(self.request, company_id)
        qs = AttendanceRecord.objects.filter(company_id=company_id).select_related("user", "shift")
        if not _is_unconfigured_legacy_user(self.request.user):
            _require_page_view(self.request.user, "attendance", "self_service", "hr_dashboard", "payroll", "hr_reports_audit")
        can_view_team = (
            self.request.user.is_superuser
            or _has_page_edit(self.request.user, "attendance")
            or _has_page_view(self.request.user, "hr_reports_audit", "payroll")
        )
        if not can_view_team:
            qs = qs.filter(user=self.request.user)
        elif self.request.query_params.get("user"):
            qs = qs.filter(user_id=self.request.query_params.get("user"))

        date_param = self.request.query_params.get("date")
        if date_param:
            qs = qs.filter(date=date_param)

        from_date = self.request.query_params.get("from_date")
        to_date = self.request.query_params.get("to_date")
        if from_date and to_date:
            qs = qs.filter(date__gte=from_date, date__lte=to_date)

        return qs.order_by("-date", "user__username")

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        company_id = self.kwargs["company_id"]
        company = _get_company_for_hrms(request, company_id)
        _require_page_edit(request.user, "attendance", message="You need Attendance Edit permission to mark manual attendance.")

        target_user_id = request.data.get("user")
        target_user = get_object_or_404(User, id=target_user_id)
        att_date_raw = request.data.get("date")
        if not att_date_raw:
            raise exceptions.ValidationError({"date": "Attendance date is required."})
        att_date = date.fromisoformat(str(att_date_raw))

        if att_date > timezone.localdate():
            raise exceptions.ValidationError({"date": "Cannot mark attendance for a future date."})

        month_str = att_date.strftime("%Y-%m")
        if is_payroll_locked(company_id, month_str):
            raise exceptions.ValidationError({"detail": f"Attendance for {month_str} is locked because payroll is processed/approved."})

        raw_ci = request.data.get("check_in") or None
        raw_co = request.data.get("check_out") or None
        raw_status = request.data.get("status") or "PRESENT"
        notes = _safe_str(request.data.get("notes") or request.data.get("remarks"))

        try:
            metrics = compute_attendance_metrics(
                company_id=company_id,
                user=target_user,
                att_date=att_date,
                check_in=raw_ci,
                check_out=raw_co,
                status=raw_status,
            )
        except DjangoValidationError as exc:
            raise exceptions.ValidationError({"detail": exc.message})

        existing = AttendanceRecord.objects.filter(company=company, user=target_user, date=att_date).first()
        before_snap = {"status": existing.status, "working_hours": str(existing.working_hours)} if existing else None

        record, created = AttendanceRecord.objects.update_or_create(
            company=company,
            user=target_user,
            date=att_date,
            defaults={
                "check_in": metrics["check_in"],
                "check_out": metrics["check_out"],
                "status": metrics["status"],
                "working_hours": metrics["working_hours"],
                "overtime_hours": metrics["overtime_hours"],
                "is_late": metrics["is_late"],
                "is_early_exit": metrics["is_early_exit"],
                "shift": metrics["shift"],
                "notes": notes,
                "is_manual": True,
            },
        )

        audit_record(
            actor=request.user,
            action="hrms.attendance.created" if created else "hrms.attendance.updated",
            target_type="AttendanceRecord",
            target_id=record.id,
            company=company,
            before=before_snap,
            after={"user": target_user.id, "date": att_date.isoformat(), "status": record.status, "working_hours": str(record.working_hours)},
        )

        serializer = AttendanceRecordSerializer(record)
        return Response(serializer.data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class AttendanceDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = AttendanceRecordSerializer

    def get_queryset(self):
        company_id = self.kwargs["company_id"]
        _get_company_for_hrms(self.request, company_id)
        qs = AttendanceRecord.objects.filter(company_id=company_id)
        if self.request.method not in ("GET", "HEAD", "OPTIONS"):
            _require_page_edit(self.request.user, "attendance")
        elif not _is_unconfigured_legacy_user(self.request.user):
            _require_page_view(self.request.user, "attendance", "self_service", "hr_dashboard", "payroll", "hr_reports_audit")
        can_view_team = (
            self.request.user.is_superuser
            or _has_page_edit(self.request.user, "attendance")
            or _has_page_view(self.request.user, "hr_reports_audit", "payroll")
        )
        if not can_view_team:
            qs = qs.filter(user=self.request.user)
        return qs

    @transaction.atomic
    def partial_update(self, request, *args, **kwargs):
        company_id = self.kwargs["company_id"]
        company = _get_company_for_hrms(request, company_id)
        _require_page_edit(request.user, "attendance")
        instance = self.get_object()

        month_str = instance.date.strftime("%Y-%m")
        if is_payroll_locked(company_id, month_str):
            raise exceptions.ValidationError({"detail": f"Attendance for {month_str} is locked because payroll is processed/approved."})

        before_snap = {"status": instance.status, "working_hours": str(instance.working_hours)}
        raw_ci = request.data.get("check_in", instance.check_in)
        if "check_in" in request.data and (request.data["check_in"] == "" or request.data["check_in"] is None):
            raw_ci = None
        raw_co = request.data.get("check_out", instance.check_out)
        if "check_out" in request.data and (request.data["check_out"] == "" or request.data["check_out"] is None):
            raw_co = None
        raw_status = request.data.get("status", instance.status)

        try:
            metrics = compute_attendance_metrics(
                company_id=company_id,
                user=instance.user,
                att_date=instance.date,
                check_in=raw_ci,
                check_out=raw_co,
                status=raw_status,
                shift=instance.shift,
            )
        except DjangoValidationError as exc:
            raise exceptions.ValidationError({"detail": exc.message})

        instance.check_in = metrics["check_in"]
        instance.check_out = metrics["check_out"]
        instance.status = metrics["status"]
        instance.working_hours = metrics["working_hours"]
        instance.overtime_hours = metrics["overtime_hours"]
        instance.is_late = metrics["is_late"]
        instance.is_early_exit = metrics["is_early_exit"]
        instance.shift = metrics["shift"]
        if "notes" in request.data or "remarks" in request.data:
            instance.notes = _safe_str(request.data.get("notes") if "notes" in request.data else request.data.get("remarks"))
        instance.is_manual = True
        instance.save()

        audit_record(
            actor=request.user,
            action="hrms.attendance.updated",
            target_type="AttendanceRecord",
            target_id=instance.id,
            company=company,
            before=before_snap,
            after={"status": instance.status, "working_hours": str(instance.working_hours), "notes": instance.notes},
        )
        return Response(AttendanceRecordSerializer(instance).data)

    @transaction.atomic
    def perform_destroy(self, instance):
        company_id = self.kwargs["company_id"]
        company = _get_company_for_hrms(self.request, company_id)
        _require_page_edit(self.request.user, "attendance")
        month_str = instance.date.strftime("%Y-%m")
        if is_payroll_locked(company_id, month_str):
            raise exceptions.ValidationError({"detail": f"Attendance for {month_str} is locked."})
        aid = instance.id
        instance.delete()
        audit_record(actor=self.request.user, action="hrms.attendance.deleted", target_type="AttendanceRecord", target_id=aid, company=company)


class AttendanceBulkMarkView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, company_id):
        company = _get_company_for_hrms(request, company_id)
        _require_page_edit(request.user, "attendance")

        att_date_raw = request.data.get("date")
        if not att_date_raw:
            raise exceptions.ValidationError({"date": "Date is required."})
        att_date = date.fromisoformat(str(att_date_raw))
        if att_date > timezone.localdate():
            raise exceptions.ValidationError({"date": "Cannot bulk mark attendance for a future date."})

        month_str = att_date.strftime("%Y-%m")
        if is_payroll_locked(company_id, month_str):
            raise exceptions.ValidationError({"detail": f"Attendance for {month_str} is locked."})

        target_status = request.data.get("status") or "PRESENT"
        overwrite = bool(request.data.get("overwrite", False))

        users = User.objects.filter(
            company_memberships__company=company,
            company_memberships__is_active=True,
            is_active=True,
        ).filter(Q(joining_date__isnull=True) | Q(joining_date__lte=att_date)).distinct()

        marked = 0
        for u in users:
            prof = getattr(u, "employee_profile", None)
            if prof and prof.exit_date and prof.exit_date < att_date:
                continue
            existing = AttendanceRecord.objects.filter(company=company, user=u, date=att_date).first()
            if existing and not overwrite:
                continue
            AttendanceRecord.objects.update_or_create(
                company=company,
                user=u,
                date=att_date,
                defaults={"status": target_status, "is_manual": True},
            )
            marked += 1

        audit_record(
            actor=request.user,
            action="hrms.attendance.bulk_marked",
            target_type="AttendanceRecord",
            target_id=company.id,
            company=company,
            after={"date": att_date.isoformat(), "status": target_status, "count": marked},
        )
        return Response({"marked": marked, "date": att_date.isoformat(), "status": target_status})


class AttendanceCheckInView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, company_id):
        _get_company_for_hrms(request, company_id)
        target_user_id = request.data.get("user_id") or request.user.id
        if int(target_user_id) != request.user.id:
            _require_page_edit(request.user, "attendance")
        elif not _is_unconfigured_legacy_user(request.user):
            _require_page_view(request.user, "attendance", "self_service")
        target_user = get_object_or_404(User, id=target_user_id)
        try:
            record = do_check_in(user=target_user, company_id=company_id, actor=request.user)
        except DjangoValidationError as exc:
            raise exceptions.ValidationError({"detail": exc.message})
        return Response(AttendanceRecordSerializer(record).data)


class AttendanceCheckOutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, company_id):
        _get_company_for_hrms(request, company_id)
        target_user_id = request.data.get("user_id") or request.user.id
        if int(target_user_id) != request.user.id:
            _require_page_edit(request.user, "attendance")
        elif not _is_unconfigured_legacy_user(request.user):
            _require_page_view(request.user, "attendance", "self_service")
        target_user = get_object_or_404(User, id=target_user_id)
        try:
            record = do_check_out(user=target_user, company_id=company_id, actor=request.user)
        except DjangoValidationError as exc:
            raise exceptions.ValidationError({"detail": exc.message})
        return Response(AttendanceRecordSerializer(record).data)


class AttendanceRegularizationListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = AttendanceRegularizationSerializer

    def get_queryset(self):
        company_id = self.kwargs["company_id"]
        _get_company_for_hrms(self.request, company_id)
        qs = AttendanceRegularization.objects.filter(company_id=company_id).select_related("user", "actioned_by")
        if not _is_unconfigured_legacy_user(self.request.user):
            _require_page_view(self.request.user, "attendance", "self_service")
        can_view_team = self.request.user.is_superuser or _has_page_edit(self.request.user, "attendance")
        if not can_view_team:
            qs = qs.filter(user=self.request.user)
        elif self.request.query_params.get("user"):
            qs = qs.filter(user_id=self.request.query_params.get("user"))
        return qs.order_by("-date", "-created_at")

    @transaction.atomic
    def perform_create(self, serializer):
        company_id = self.kwargs["company_id"]
        company = _get_company_for_hrms(self.request, company_id)
        target_user_id = self.request.data.get("user") or self.request.user.id
        if int(target_user_id) != self.request.user.id:
            _require_page_edit(self.request.user, "attendance")
        elif not _is_unconfigured_legacy_user(self.request.user):
            _require_page_view(self.request.user, "attendance", "self_service")
        target_user = get_object_or_404(User, id=target_user_id)
        reg_date = serializer.validated_data["date"]
        if reg_date > timezone.localdate():
            raise exceptions.ValidationError({"date": "Cannot request regularization for a future date."})
        if is_payroll_locked(company_id, reg_date.strftime("%Y-%m")):
            raise exceptions.ValidationError({"date": "Cannot request regularization for a payroll-locked month."})
        obj = serializer.save(company=company, user=target_user)
        audit_record(actor=self.request.user, action="hrms.regularization.created", target_type="AttendanceRegularization", target_id=obj.id, company=company, after={"date": reg_date.isoformat(), "reason": obj.reason})


class AttendanceRegularizationDecisionView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, company_id, reg_id):
        company = _get_company_for_hrms(request, company_id)
        _require_page_edit(request.user, "attendance")
        reg = get_object_or_404(AttendanceRegularization, id=reg_id, company_id=company_id)
        if reg.status != "PENDING":
            raise exceptions.ValidationError({"detail": "Regularization request has already been decided."})

        decision = _safe_str(request.data.get("decision")).upper()
        if decision not in ["APPROVED", "REJECTED"]:
            raise exceptions.ValidationError({"detail": "Decision must be APPROVED or REJECTED."})

        if is_payroll_locked(company_id, reg.date.strftime("%Y-%m")):
            raise exceptions.ValidationError({"detail": "Cannot approve/reject regularization for a payroll-locked month."})

        reg.status = decision
        reg.actioned_by = request.user
        reg.actioned_at = timezone.now()
        reg.rejection_reason = _safe_str(request.data.get("rejection_reason"))
        reg.save()

        if decision == "APPROVED":
            try:
                metrics = compute_attendance_metrics(
                    company_id=company_id,
                    user=reg.user,
                    att_date=reg.date,
                    check_in=reg.check_in,
                    check_out=reg.check_out,
                    status="PRESENT",
                )
            except DjangoValidationError as exc:
                raise exceptions.ValidationError({"detail": exc.message})

            AttendanceRecord.objects.update_or_create(
                company=company,
                user=reg.user,
                date=reg.date,
                defaults={
                    "check_in": metrics["check_in"],
                    "check_out": metrics["check_out"],
                    "working_hours": metrics["working_hours"],
                    "overtime_hours": metrics["overtime_hours"],
                    "is_late": metrics["is_late"],
                    "is_early_exit": metrics["is_early_exit"],
                    "shift": metrics["shift"],
                    "status": metrics["status"],
                    "notes": f"Regularized: {reg.reason}",
                    "is_manual": True,
                },
            )

        audit_record(actor=request.user, action=f"hrms.regularization.{decision.lower()}", target_type="AttendanceRegularization", target_id=reg.id, company=company, after={"status": decision, "date": reg.date.isoformat()})
        return Response(AttendanceRegularizationSerializer(reg).data)


# ==============================================================================
# LEAVE REQUESTS
# ==============================================================================

class LeaveRequestListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = LeaveRequestSerializer

    def get_queryset(self):
        company_id = self.kwargs["company_id"]
        _get_company_for_hrms(self.request, company_id)
        qs = LeaveRequest.objects.filter(company_id=company_id).select_related("user", "leave_type", "actioned_by")
        if not _is_unconfigured_legacy_user(self.request.user):
            _require_page_view(self.request.user, "leave", "self_service", "hr_dashboard", "hr_reports_audit")
        can_view_team = (
            self.request.user.is_superuser
            or _has_page_edit(self.request.user, "leave")
            or _has_page_view(self.request.user, "hr_reports_audit")
        )
        if not can_view_team:
            qs = qs.filter(user=self.request.user)
        elif self.request.query_params.get("user"):
            qs = qs.filter(user_id=self.request.query_params.get("user"))

        status_param = self.request.query_params.get("status")
        if status_param and status_param != "ALL":
            qs = qs.filter(status=status_param.upper())

        return qs.order_by("-from_date", "-created_at")

    @transaction.atomic
    def perform_create(self, serializer):
        company_id = self.kwargs["company_id"]
        company = _get_company_for_hrms(self.request, company_id)
        target_user_id = self.request.data.get("user") or self.request.user.id
        if int(target_user_id) != self.request.user.id:
            _require_page_edit(self.request.user, "leave")
        elif not _is_unconfigured_legacy_user(self.request.user):
            _require_page_view(self.request.user, "leave", "self_service")
        target_user = get_object_or_404(User, id=target_user_id)

        from_d = serializer.validated_data["from_date"]
        to_d = serializer.validated_data["to_date"]
        if to_d < from_d:
            raise exceptions.ValidationError({"to_date": "To date cannot be earlier than From date."})

        is_half_day = bool(serializer.validated_data.get("is_half_day", False))
        if is_half_day and from_d != to_d:
            raise exceptions.ValidationError({"is_half_day": "Half-day leave must have matching From and To dates."})

        leave_type = serializer.validated_data.get("leave_type")
        if not leave_type:
            raise exceptions.ValidationError({"leave_type": "Leave type is required."})

        # Check overlap with PENDING or APPROVED requests in this company
        overlap = LeaveRequest.objects.filter(
            company=company,
            user=target_user,
            status__in=["PENDING", "APPROVED"],
            from_date__lte=to_d,
            to_date__gte=from_d,
        ).first()
        if overlap:
            raise exceptions.ValidationError({
                "detail": f"Overlapping {overlap.status.lower()} leave request exists ({overlap.from_date} to {overlap.to_date})."
            })

        computed_days = calculate_leave_days(company_id, target_user, from_d, to_d, is_half_day=is_half_day)
        if computed_days <= 0:
            raise exceptions.ValidationError({"detail": "Selected range has 0 working days (all days are holidays or weekly offs)."})

        if leave_type.is_paid:
            balances = {b["leave_type"]: b for b in get_leave_balances(company_id, target_user, from_d.year)}
            bal = balances.get(leave_type.id)
            if bal and computed_days > Decimal(str(bal["remaining"])):
                raise exceptions.ValidationError({
                    "detail": f"Insufficient leave balance. Requested {computed_days} day(s), remaining {bal['remaining']} day(s) for {leave_type.name}."
                })

        obj = serializer.save(company=company, user=target_user, days=computed_days)
        audit_record(
            actor=self.request.user,
            action="hrms.leave.applied",
            target_type="LeaveRequest",
            target_id=obj.id,
            company=company,
            after={"user": target_user.id, "leave_type": leave_type.code, "from_date": from_d.isoformat(), "to_date": to_d.isoformat(), "days": str(computed_days)},
        )


class LeaveRequestDecisionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, company_id, request_id):
        _get_company_for_hrms(request, company_id)
        _require_page_edit(request.user, "leave", message="You need Leave Edit permission to approve or reject leave requests.")
        leave_req = get_object_or_404(LeaveRequest, id=request_id, company_id=company_id)
        decision = _safe_str(request.data.get("decision")).upper()
        rejection_reason = _safe_str(request.data.get("rejection_reason"))

        try:
            decide_leave_request(
                leave_request=leave_req,
                decision=decision,
                actioned_by=request.user,
                rejection_reason=rejection_reason,
            )
        except DjangoValidationError as exc:
            raise exceptions.ValidationError({"detail": exc.message})
        return Response(LeaveRequestSerializer(leave_req).data)


class LeaveRequestCancelView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, company_id, request_id):
        _get_company_for_hrms(request, company_id)
        leave_req = get_object_or_404(LeaveRequest, id=request_id, company_id=company_id)
        can_manage_team = request.user.is_superuser or _has_page_edit(request.user, "leave")
        if leave_req.user_id != request.user.id and not can_manage_team:
            raise exceptions.PermissionDenied("You can only cancel your own leave requests.")
        if leave_req.user_id == request.user.id and not can_manage_team and not _is_unconfigured_legacy_user(request.user):
            _require_page_view(request.user, "leave", "self_service")
        try:
            cancel_leave_request(leave_request=leave_req, actor=request.user)
        except DjangoValidationError as exc:
            raise exceptions.ValidationError({"detail": exc.message})
        return Response(LeaveRequestSerializer(leave_req).data)


# ==============================================================================
# SALARY STRUCTURES & COMPANY SETTINGS
# ==============================================================================

class SalaryStructureListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = SalaryStructureSerializer

    def get_queryset(self):
        company_id = self.kwargs["company_id"]
        _get_company_for_hrms(self.request, company_id)
        qs = SalaryStructure.objects.filter(company_id=company_id).select_related("user")
        if not _is_unconfigured_legacy_user(self.request.user):
            _require_page_view(self.request.user, "payroll", "self_service", "hr_reports_audit")
        can_view_all = self.request.user.is_superuser or _has_page_view(self.request.user, "payroll", "hr_reports_audit")
        if not can_view_all:
            qs = qs.filter(user=self.request.user)
        elif self.request.query_params.get("user"):
            qs = qs.filter(user_id=self.request.query_params.get("user"))

        return qs.order_by("-effective_from", "-id")

    @transaction.atomic
    def perform_create(self, serializer):
        company_id = self.kwargs["company_id"]
        company = _get_company_for_hrms(self.request, company_id)
        _require_page_edit(self.request.user, "payroll")
        obj = serializer.save(company=company)
        audit_record(actor=self.request.user, action="hrms.salary_structure.created", target_type="SalaryStructure", target_id=obj.id, company=company, after={"user": obj.user_id, "basic": str(obj.basic), "net_salary": str(obj.net_salary)})


class SalaryStructureDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = SalaryStructureSerializer

    def get_queryset(self):
        company_id = self.kwargs["company_id"]
        _get_company_for_hrms(self.request, company_id)
        qs = SalaryStructure.objects.filter(company_id=company_id)
        if self.request.method not in ("GET", "HEAD", "OPTIONS"):
            _require_page_edit(self.request.user, "payroll")
        elif not _is_unconfigured_legacy_user(self.request.user):
            _require_page_view(self.request.user, "payroll", "self_service", "hr_reports_audit")
        can_view_all = self.request.user.is_superuser or _has_page_view(self.request.user, "payroll", "hr_reports_audit")
        if not can_view_all:
            qs = qs.filter(user=self.request.user)
        return qs

    @transaction.atomic
    def perform_update(self, serializer):
        company_id = self.kwargs["company_id"]
        company = _get_company_for_hrms(self.request, company_id)
        _require_page_edit(self.request.user, "payroll")
        obj = serializer.save()
        audit_record(actor=self.request.user, action="hrms.salary_structure.updated", target_type="SalaryStructure", target_id=obj.id, company=company, after={"user": obj.user_id, "basic": str(obj.basic), "net_salary": str(obj.net_salary)})

    @transaction.atomic
    def perform_destroy(self, instance):
        company_id = self.kwargs["company_id"]
        company = _get_company_for_hrms(self.request, company_id)
        _require_page_edit(self.request.user, "payroll")
        sid = instance.id
        instance.delete()
        audit_record(actor=self.request.user, action="hrms.salary_structure.deleted", target_type="SalaryStructure", target_id=sid, company=company)


class HrmsCompanySettingsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, company_id):
        _get_company_for_hrms(request, company_id)
        if not _is_unconfigured_legacy_user(request.user):
            _require_page_view(request.user, "payroll", "hr_dashboard", "attendance", "leave", "holidays_shifts", "designations", "employees", "self_service")
        settings_obj = get_company_settings(company_id)
        return Response(HrmsCompanySettingsSerializer(settings_obj).data)

    @transaction.atomic
    def patch(self, request, company_id):
        company = _get_company_for_hrms(request, company_id)
        _require_page_edit(request.user, "payroll", "designations")
        settings_obj = get_company_settings(company_id)
        serializer = HrmsCompanySettingsSerializer(settings_obj, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        audit_record(actor=request.user, action="hrms.settings.updated", target_type="HrmsCompanySettings", target_id=settings_obj.id, company=company, after=serializer.data)
        return Response(serializer.data)


# ==============================================================================
# PAYROLL RUNS, PREVIEW, PROCESS, APPROVE, REVERT, ADJUSTMENTS & RECORDS
# ==============================================================================

class PayrollRunListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = PayrollRunSerializer

    def get_queryset(self):
        company_id = self.kwargs["company_id"]
        _get_company_for_hrms(self.request, company_id)
        _require_page_view(self.request.user, "payroll", "hr_reports_audit")
        qs = PayrollRun.objects.filter(company_id=company_id)
        month = self.request.query_params.get("month")
        if month:
            qs = qs.filter(month=month)
        return qs.order_by("-month")


class PayrollPreviewView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, company_id):
        _get_company_for_hrms(request, company_id)
        _require_page_view(request.user, "payroll", "hr_reports_audit")
        month = request.query_params.get("month") or timezone.localdate().strftime("%Y-%m")
        unmarked_param = request.query_params.get("unmarked_paid")
        unmarked_override = None
        if unmarked_param is not None:
            unmarked_override = str(unmarked_param).lower() in ("1", "true", "yes", "paid")
        run = PayrollRun.objects.filter(company_id=company_id, month=month).first()
        rows = compute_payroll_preview(company_id, month, unmarked_paid_override=unmarked_override)
        return Response({
            "month": month,
            "run": PayrollRunSerializer(run).data if run else {"company": company_id, "month": month, "status": "DRAFT"},
            "rows": rows,
            "records": rows,
            "settings": HrmsCompanySettingsSerializer(get_company_settings(company_id)).data,
        })


class PayrollRecordListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = PayrollRecordSerializer

    def get_queryset(self):
        company_id = self.kwargs["company_id"]
        _get_company_for_hrms(self.request, company_id)
        qs = PayrollRecord.objects.filter(company_id=company_id).select_related("user", "user__employee_profile")
        if not _is_unconfigured_legacy_user(self.request.user):
            _require_page_view(self.request.user, "payroll", "self_service", "hr_reports_audit")
        can_view_all = self.request.user.is_superuser or _has_page_view(self.request.user, "payroll", "hr_reports_audit")
        if not can_view_all:
            qs = qs.filter(user=self.request.user)
        elif self.request.query_params.get("user"):
            qs = qs.filter(user_id=self.request.query_params.get("user"))

        month = self.request.query_params.get("month")
        if month:
            qs = qs.filter(month=month)

        return qs.order_by("-month", "user__username")


class PayrollAdjustmentView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, company_id):
        company = _get_company_for_hrms(request, company_id)
        _require_page_edit(request.user, "payroll")
        month = request.data.get("month") or timezone.localdate().strftime("%Y-%m")
        if is_payroll_locked(company_id, month):
            raise exceptions.ValidationError({"detail": f"Payroll for {month} is locked. Revert to Draft before editing adjustments."})

        user_id = request.data.get("user_id") or request.data.get("user")
        target_user = get_object_or_404(User, id=user_id)
        amount = Decimal(str(request.data.get("amount") or 0))
        note = _safe_str(request.data.get("note"))

        adj, _ = PayrollAdjustment.objects.update_or_create(
            company=company,
            user=target_user,
            month=month,
            defaults={"amount": amount, "note": note, "updated_by": request.user},
        )
        audit_record(actor=request.user, action="hrms.payroll.adjustment", target_type="PayrollAdjustment", target_id=adj.id, company=company, after={"user": target_user.id, "month": month, "amount": str(amount)})
        return Response(PayrollAdjustmentSerializer(adj).data)


class PayrollProcessView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, company_id):
        _get_company_for_hrms(request, company_id)
        _require_page_edit(request.user, "payroll")
        month = request.data.get("month") or timezone.localdate().strftime("%Y-%m")
        unmarked_override = request.data.get("unmarked_paid")
        if unmarked_override is None:
            unmarked_override = request.data.get("treat_unmarked_as_paid")
        try:
            run, records = process_monthly_payroll(
                company_id=company_id,
                month=month,
                actor=request.user,
                unmarked_paid_override=unmarked_override,
            )
        except DjangoValidationError as exc:
            raise exceptions.ValidationError({"detail": exc.message})
        return Response({
            "run": PayrollRunSerializer(run).data,
            "records": PayrollRecordSerializer(records, many=True).data,
        })


class PayrollApproveView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, company_id):
        company = _get_company_for_hrms(request, company_id)
        _require_page_edit(request.user, "payroll")
        month = request.data.get("month") or timezone.localdate().strftime("%Y-%m")
        run = PayrollRun.objects.filter(company=company, month=month).first()
        if not run or run.status not in ("PROCESSED", "APPROVED"):
            raise exceptions.ValidationError({"detail": "Process payroll before approving."})
        run.status = "APPROVED"
        run.approved_by = request.user
        run.approved_at = timezone.now()
        run.save()
        PayrollRecord.objects.filter(company=company, month=month).exclude(status="PAID").update(status="APPROVED")
        audit_record(actor=request.user, action="hrms.payroll.approved", target_type="PayrollRun", target_id=run.id, company=company, after={"month": month, "status": "APPROVED"})
        return Response(PayrollRunSerializer(run).data)


class PayrollRevertView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, company_id):
        company = _get_company_for_hrms(request, company_id)
        _require_page_edit(request.user, "payroll")
        month = request.data.get("month") or timezone.localdate().strftime("%Y-%m")
        target_status = _safe_str(request.data.get("target_status")) or "DRAFT"
        if target_status not in ("DRAFT", "PROCESSED"):
            target_status = "DRAFT"
        run = PayrollRun.objects.filter(company=company, month=month).first()
        if not run:
            return Response({"status": "DRAFT", "month": month})
        if run.status == "PAID":
            raise exceptions.ValidationError({"detail": "Fully paid payroll runs cannot be reverted."})
        prev = run.status
        run.status = target_status
        run.save(update_fields=["status", "updated_at"])
        PayrollRecord.objects.filter(company=company, month=month).exclude(status="PAID").update(status=target_status)
        audit_record(actor=request.user, action="hrms.payroll.reverted", target_type="PayrollRun", target_id=run.id, company=company, before={"status": prev}, after={"status": target_status, "month": month})
        return Response(PayrollRunSerializer(run).data)


class PayrollMarkAllPaidView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, company_id):
        company = _get_company_for_hrms(request, company_id)
        _require_page_edit(request.user, "payroll")
        month = request.data.get("month") or timezone.localdate().strftime("%Y-%m")
        run = PayrollRun.objects.filter(company=company, month=month).first()
        if not run or run.status not in ("PROCESSED", "APPROVED"):
            run, _ = process_monthly_payroll(company_id=company_id, month=month, actor=request.user)
        today = timezone.localdate()
        PayrollRecord.objects.filter(company=company, month=month).update(
            status="PAID",
            payment_date=today,
            payment_mode=_safe_str(request.data.get("payment_mode")) or "BANK_TRANSFER",
        )
        run.status = "PAID"
        run.paid_by = request.user
        run.paid_at = timezone.now()
        run.save()
        audit_record(actor=request.user, action="hrms.payroll.disbursed", target_type="PayrollRun", target_id=run.id, company=company, after={"month": month, "status": "PAID"})
        return Response(PayrollRunSerializer(run).data)


class PayrollMarkPaidView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, company_id):
        company = _get_company_for_hrms(request, company_id)
        _require_page_edit(request.user, "payroll")
        month = request.data.get("month") or timezone.localdate().strftime("%Y-%m")
        user_id = request.data.get("user_id")
        amount = request.data.get("amount")

        record = PayrollRecord.objects.filter(company=company, user_id=user_id, month=month).first()
        if not record:
            run, records = process_monthly_payroll(company_id=company_id, month=month, actor=request.user)
            record = PayrollRecord.objects.filter(company=company, user_id=user_id, month=month).first()
        if not record:
            user = get_object_or_404(User, id=user_id)
            record = PayrollRecord.objects.create(
                company=company,
                user=user,
                month=month,
                net_salary=Decimal(str(amount or 0)),
                gross_salary=Decimal(str(amount or 0)),
            )

        record.status = "PAID"
        record.payment_date = timezone.localdate()
        record.payment_mode = _safe_str(request.data.get("payment_mode")) or "BANK_TRANSFER"
        record.reference_number = _safe_str(request.data.get("reference_number"))
        record.save()

        audit_record(actor=request.user, action="hrms.payroll.marked_paid", target_type="PayrollRecord", target_id=record.id, company=company, after={"user": record.user_id, "month": month, "net_salary": str(record.net_salary)})
        return Response(PayrollRecordSerializer(record).data)


class PayrollMarkUnpaidView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, company_id):
        company = _get_company_for_hrms(request, company_id)
        _require_page_edit(request.user, "payroll")
        month = request.data.get("month")
        user_id = request.data.get("user_id")

        record = PayrollRecord.objects.filter(company=company, user_id=user_id, month=month).first()
        if record:
            record.status = "PROCESSED"
            record.payment_date = None
            record.save()
            audit_record(actor=request.user, action="hrms.payroll.marked_unpaid", target_type="PayrollRecord", target_id=record.id, company=company, after={"user": record.user_id, "month": month})
        return Response({"status": "unmarked"})


# ==============================================================================
# HRMS AUDIT LOGS
# ==============================================================================

class HrmsAuditLogListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = HrmsAuditLogSerializer

    def get_queryset(self):
        company_id = self.kwargs["company_id"]
        _get_company_for_hrms(self.request, company_id)
        _require_page_view(self.request.user, "hr_reports_audit")
        return (
            AuditLog.objects.filter(company_id=company_id, action__startswith="hrms.")
            .select_related("actor", "company")
            .order_by("-created_at", "-id")[:250]
        )
