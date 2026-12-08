from datetime import date, time, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from apps.companies.models import Company, CompanyMembership
from apps.hrms.models import (
    AttendanceRecord,
    Department,
    EmployeeProfile,
    EmployeeShiftAssignment,
    Holiday,
    HrmsCompanySettings,
    LeaveBalanceLedger,
    LeaveRequest,
    LeaveType,
    PayrollRecord,
    PayrollRun,
    SalaryStructure,
    Shift,
)

User = get_user_model()


class HrmsProductionTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.comp_a = Company.objects.create(code="CMHP", legal_name="CMHP Pharma Pvt Ltd", display_name="CMHP Pharma")
        self.comp_b = Company.objects.create(code="TEJ", legal_name="Tej Biocare Pvt Ltd", display_name="Tej Biocare")

        self.admin = User.objects.create_user(
            username="qa_admin",
            email="qa_admin@example.com",
            password="StrongPassword!1",
            first_name="QA",
            last_name="Admin",
            is_superuser=True,
            is_staff=True,
            employment_status="active",
        )
        CompanyMembership.objects.create(company=self.comp_a, user=self.admin, is_active=True)
        CompanyMembership.objects.create(company=self.comp_b, user=self.admin, is_active=True)

        self.emp_a = User.objects.create_user(
            username="emp_a1",
            email="emp_a1@example.com",
            password="StrongPassword!1",
            first_name="Aarav",
            last_name="Shah",
            employee_id="EMP-A01",
            department="Production",
            designation="Chemist",
            joining_date=date(2026, 1, 1),
            employment_status="active",
        )
        CompanyMembership.objects.create(company=self.comp_a, user=self.emp_a, is_active=True)
        EmployeeProfile.objects.create(
            user=self.emp_a,
            pan="ABCDE1234F",
            bank_account_number="1234567890",
            bank_ifsc="SBIN0001234",
        )

        self.emp_b = User.objects.create_user(
            username="emp_b1",
            email="emp_b1@example.com",
            password="StrongPassword!1",
            first_name="Bhavna",
            last_name="Patel",
            employee_id="EMP-B01",
            department="QC",
            designation="Analyst",
            joining_date=date(2026, 11, 16),  # Mid-month joiner for proration test
            employment_status="active",
        )
        CompanyMembership.objects.create(company=self.comp_b, user=self.emp_b, is_active=True)
        EmployeeProfile.objects.create(user=self.emp_b, pan="ZZZZZ9999Z")

        self.dept_a = Department.objects.create(company=self.comp_a, name="Production", code="PROD")
        self.dept_b = Department.objects.create(company=self.comp_b, name="QC Lab", code="QC")

        self.shift_day = Shift.objects.create(
            company=self.comp_a,
            name="Day Shift A",
            start_time=time(9, 0),
            end_time=time(18, 0),
            break_minutes=60,
            grace_period_mins=15,
            half_day_hours=Decimal("4.5"),
            full_day_hours=Decimal("8.0"),
            overtime_after_hours=Decimal("9.0"),
            is_overnight=False,
            weekly_off="Sunday",
        )
        self.shift_night = Shift.objects.create(
            company=self.comp_b,
            name="Night Shift B",
            start_time=time(22, 0),
            end_time=time(6, 0),
            break_minutes=30,
            grace_period_mins=10,
            half_day_hours=Decimal("4.0"),
            full_day_hours=Decimal("7.5"),
            overtime_after_hours=Decimal("8.5"),
            is_overnight=True,
            weekly_off="Sunday",
        )

    def test_company_isolation_and_employee_pii_protection(self):
        # Superuser only sees Company A employees on Company A endpoint, Company B on Company B endpoint
        self.client.force_authenticate(self.admin)
        res_a = self.client.get(f"/api/v1/companies/{self.comp_a.id}/hrms/employees/")
        self.assertEqual(res_a.status_code, 200)
        ids_a = {r["id"] for r in res_a.json()}
        self.assertIn(self.emp_a.id, ids_a)
        self.assertNotIn(self.emp_b.id, ids_a)

        # Normal employee can view non-PII directory for their company only, without PAN/Bank/Salary
        self.client.force_authenticate(self.emp_a)
        res_dir = self.client.get(f"/api/v1/companies/{self.comp_a.id}/hrms/employees/")
        self.assertEqual(res_dir.status_code, 200)
        for row in res_dir.json():
            self.assertNotIn("pan", row)
            self.assertNotIn("bank_account_number", row)
            self.assertNotIn("monthly_salary", row)

        # Normal employee cannot access Company B employees
        res_forbidden = self.client.get(f"/api/v1/companies/{self.comp_b.id}/hrms/employees/")
        self.assertIn(res_forbidden.status_code, (403, 404))

    def test_employee_creation_with_optional_fields(self):
        self.client.force_authenticate(self.admin)
        res = self.client.post(
            f"/api/v1/companies/{self.comp_a.id}/hrms/employees/",
            {
                "first_name": "Kiran",
                "last_name": "Desai",
                "username": "kiran_d",
                "email": "kiran_d@example.com",
                "password": "TestPass@123",
                "employee_id": "EMP-A99",
                "department": "",
                "dob": None,
                "joining_date": "2026-05-01",
                "employment_status": "ACTIVE",
                "pan": "",
            },
            format="json",
        )
        self.assertEqual(res.status_code, 201, res.content)
        self.assertEqual(res.json()["employee_id"], "EMP-A99")
        self.assertEqual(res.json()["employment_status"], "active")

    def test_shift_date_effective_assignment_and_overnight_attendance(self):
        self.client.force_authenticate(self.admin)
        # Assign night shift to emp_b effective 2026-11-16
        EmployeeShiftAssignment.objects.create(
            company=self.comp_b,
            user=self.emp_b,
            shift=self.shift_night,
            effective_from=date(2026, 11, 16),
        )
        # Mark overnight shift: Nov 18 22:05 IST -> Nov 19 06:35 IST (8.5h gross - 0.5h break = 8.0h net)
        res = self.client.post(
            f"/api/v1/companies/{self.comp_b.id}/hrms/attendance/",
            {
                "user": self.emp_b.id,
                "date": "2026-11-18",
                "check_in": "2026-11-18T22:05:00+05:30",
                "check_out": "2026-11-19T06:35:00+05:30",
            },
            format="json",
        )
        self.assertEqual(res.status_code, 201, res.content)
        data = res.json()
        self.assertEqual(Decimal(str(data["working_hours"])), Decimal("8.00"))
        self.assertEqual(data["status"], "PRESENT")
        self.assertFalse(data["is_late"])

        # Same user can also have attendance in Company A if assigned there (company-scoped unique constraint)
        CompanyMembership.objects.create(company=self.comp_a, user=self.emp_b, is_active=True)
        res2 = self.client.post(
            f"/api/v1/companies/{self.comp_a.id}/hrms/attendance/",
            {"user": self.emp_b.id, "date": "2026-11-18", "status": "PRESENT"},
            format="json",
        )
        self.assertEqual(res2.status_code, 201)

    def test_holiday_duplicate_protection_and_leave_ledger_flow(self):
        self.client.force_authenticate(self.admin)
        Holiday.objects.create(company=self.comp_a, name="Founders Day", date=date(2026, 11, 25), holiday_type="COMPANY")
        # Duplicate date in same company fails with 400
        dup = self.client.post(
            f"/api/v1/companies/{self.comp_a.id}/hrms/holidays/",
            {"name": "Dup", "date": "2026-11-25", "type": "COMPANY"},
            format="json",
        )
        self.assertEqual(dup.status_code, 400)
        # Same date in Company B succeeds!
        ok_b = self.client.post(
            f"/api/v1/companies/{self.comp_b.id}/hrms/holidays/",
            {"name": "Unit B Day", "date": "2026-11-25", "type": "COMPANY"},
            format="json",
        )
        self.assertEqual(ok_b.status_code, 201)

        # Leave across Nov 24-26 (Nov 25 is holiday => should be 2 working days!)
        cl = LeaveType.objects.create(company=self.comp_a, name="Casual Leave", code="CL", days_allowed=Decimal("12.0"), is_paid=True)
        self.client.force_authenticate(self.emp_a)
        req_res = self.client.post(
            f"/api/v1/companies/{self.comp_a.id}/hrms/leave-requests/",
            {"leave_type": cl.id, "from_date": "2026-11-24", "to_date": "2026-11-26", "reason": "Family"},
            format="json",
        )
        self.assertEqual(req_res.status_code, 201, req_res.content)
        leave_id = req_res.json()["id"]
        self.assertEqual(Decimal(str(req_res.json()["days"])), Decimal("2.0"))

        # Approve leave -> creates ledger DEBIT (-2) and Attendance LEAVE rows on Nov 24 & Nov 26 (not Nov 25 holiday)
        self.client.force_authenticate(self.admin)
        dec_res = self.client.post(
            f"/api/v1/companies/{self.comp_a.id}/hrms/leave-requests/{leave_id}/decision/",
            {"decision": "APPROVED"},
            format="json",
        )
        self.assertEqual(dec_res.status_code, 200, dec_res.content)
        self.assertEqual(AttendanceRecord.objects.filter(company=self.comp_a, user=self.emp_a, status="LEAVE").count(), 2)
        self.assertFalse(AttendanceRecord.objects.filter(company=self.comp_a, user=self.emp_a, date=date(2026, 11, 25), status="LEAVE").exists())

        # Cancel leave -> restores balance and cleans up LEAVE attendance records
        self.client.force_authenticate(self.emp_a)
        can_res = self.client.post(f"/api/v1/companies/{self.comp_a.id}/hrms/leave-requests/{leave_id}/cancel/")
        self.assertEqual(can_res.status_code, 200)
        self.assertEqual(AttendanceRecord.objects.filter(company=self.comp_a, user=self.emp_a, status="LEAVE").count(), 0)
        bal_res = self.client.get(f"/api/v1/companies/{self.comp_a.id}/hrms/leave-balances/?year=2026")
        bal_body = bal_res.json()
        bal_list = bal_body.get("balances", bal_body) if isinstance(bal_body, dict) else bal_body
        cl_bal = [b for b in bal_list if b["leave_type_id"] == cl.id][0]
        self.assertEqual(cl_bal["remaining"], 12.0)

    def test_payroll_proration_statutory_and_company_lock_isolation(self):
        self.client.force_authenticate(self.admin)
        # Company B mid-month joiner (joined Nov 16 => 15 days out of 30 => 50% proration!)
        SalaryStructure.objects.create(
            company=self.comp_b,
            user=self.emp_b,
            effective_from=date(2026, 11, 1),
            basic=Decimal("20000"),
            allowances=Decimal("10000"),
            incentives=Decimal("0"),
            bonus=Decimal("0"),
            other=Decimal("0"),
            deductions=Decimal("0"),
        )
        # Process Nov 2026 in Company B with treat_unmarked_as_paid=True
        proc_res = self.client.post(
            f"/api/v1/companies/{self.comp_b.id}/hrms/payroll/process/",
            {"month": "2026-11", "treat_unmarked_as_paid": True},
            format="json",
        )
        self.assertEqual(proc_res.status_code, 200, proc_res.content)
        rec = PayrollRecord.objects.get(company=self.comp_b, user=self.emp_b, month="2026-11")
        # Joined Nov 16 -> 15 calendar days remaining in Nov (16..30). All unmarked paid = 15 payable days / 30 = 50%
        self.assertEqual(rec.payable_days, Decimal("15.0"))
        self.assertEqual(rec.basic, Decimal("10000.00"))
        self.assertEqual(rec.allowances, Decimal("5000.00"))
        self.assertEqual(rec.gross_salary, Decimal("15000.00"))
        # PF = 12% of min(10000, 15000) = 1200; ESI = 0.75% of 15000 = 112.50; PT = 200 (15000 >= 12000)
        self.assertEqual(rec.pf_deduction, Decimal("1200.00"))
        self.assertEqual(rec.esi_deduction, Decimal("112.50"))
        self.assertEqual(rec.pt_deduction, Decimal("200.00"))

        # Company B Nov 2026 is locked -> attendance edit in Company B fails with 400
        lock_b = self.client.post(
            f"/api/v1/companies/{self.comp_b.id}/hrms/attendance/",
            {"user": self.emp_b.id, "date": "2026-11-18", "status": "ABSENT"},
            format="json",
        )
        self.assertEqual(lock_b.status_code, 400)

        # Company A Nov 2026 is NOT locked -> attendance edit in Company A still works!
        ok_a = self.client.post(
            f"/api/v1/companies/{self.comp_a.id}/hrms/attendance/",
            {"user": self.emp_a.id, "date": "2026-11-18", "status": "PRESENT"},
            format="json",
        )
        self.assertEqual(ok_a.status_code, 201)

        # Dashboard live summary for Company A excludes Company B
        dash_a = self.client.get(f"/api/v1/companies/{self.comp_a.id}/hrms/dashboard/summary/")
        self.assertEqual(dash_a.status_code, 200)
        self.assertEqual(dash_a.json()["kpis"]["totalEmployees"], 2)  # admin + emp_a
        self.assertEqual(len(dash_a.json()["departmentHeadcount"]), 1)
