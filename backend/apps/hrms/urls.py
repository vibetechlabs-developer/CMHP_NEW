from django.urls import path

from apps.hrms.views import (
    AttendanceBulkMarkView,
    AttendanceCheckInView,
    AttendanceCheckOutView,
    AttendanceDetailView,
    AttendanceListCreateView,
    AttendanceRegularizationDecisionView,
    AttendanceRegularizationListCreateView,
    BulkShiftAssignView,
    DashboardSummaryView,
    DepartmentDetailView,
    DepartmentListCreateView,
    DesignationDetailView,
    DesignationListCreateView,
    EmployeeActivateView,
    EmployeeDeactivateView,
    EmployeeDetailView,
    EmployeeListCreateView,
    HolidayDetailView,
    HolidayListCreateView,
    HrmsAuditLogListView,
    HrmsCompanySettingsView,
    LeaveBalanceAdjustView,
    LeaveBalanceListView,
    LeaveRequestCancelView,
    LeaveRequestDecisionView,
    LeaveRequestListCreateView,
    LeaveTypeDetailView,
    LeaveTypeListCreateView,
    MyHrmsProfileView,
    PayrollAdjustmentView,
    PayrollApproveView,
    PayrollMarkAllPaidView,
    PayrollMarkPaidView,
    PayrollMarkUnpaidView,
    PayrollPreviewView,
    PayrollProcessView,
    PayrollRecordListView,
    PayrollRevertView,
    PayrollRunListView,
    SalaryStructureDetailView,
    SalaryStructureListCreateView,
    ShiftAssignmentListCreateView,
    ShiftDetailView,
    ShiftListCreateView,
)

urlpatterns = [
    # My Profile & Dashboard
    path("<int:company_id>/hrms/my-profile/", MyHrmsProfileView.as_view(), name="hrms-my-profile"),
    path("<int:company_id>/hrms/dashboard/summary/", DashboardSummaryView.as_view(), name="hrms-dashboard-summary"),

    # Company HRMS Settings
    path("<int:company_id>/hrms/settings/", HrmsCompanySettingsView.as_view(), name="hrms-settings"),

    # Employees
    path("<int:company_id>/hrms/employees/", EmployeeListCreateView.as_view(), name="hrms-employee-list-create"),
    path("<int:company_id>/hrms/employees/<int:user_id>/", EmployeeDetailView.as_view(), name="hrms-employee-detail"),
    path("<int:company_id>/hrms/employees/<int:user_id>/activate/", EmployeeActivateView.as_view(), name="hrms-employee-activate"),
    path("<int:company_id>/hrms/employees/<int:user_id>/deactivate/", EmployeeDeactivateView.as_view(), name="hrms-employee-deactivate"),

    # Departments
    path("<int:company_id>/hrms/departments/", DepartmentListCreateView.as_view(), name="hrms-department-list-create"),
    path("<int:company_id>/hrms/departments/<int:pk>/", DepartmentDetailView.as_view(), name="hrms-department-detail"),

    # Designations
    path("<int:company_id>/hrms/designations/", DesignationListCreateView.as_view(), name="hrms-designation-list-create"),
    path("<int:company_id>/hrms/designations/<int:pk>/", DesignationDetailView.as_view(), name="hrms-designation-detail"),

    # Shifts & Assignments
    path("<int:company_id>/hrms/shifts/", ShiftListCreateView.as_view(), name="hrms-shift-list-create"),
    path("<int:company_id>/hrms/shifts/bulk-assign/", BulkShiftAssignView.as_view(), name="hrms-shift-bulk-assign"),
    path("<int:company_id>/hrms/shifts/<int:pk>/", ShiftDetailView.as_view(), name="hrms-shift-detail"),
    path("<int:company_id>/hrms/shift-assignments/", ShiftAssignmentListCreateView.as_view(), name="hrms-shift-assignment-list-create"),

    # Holidays
    path("<int:company_id>/hrms/holidays/", HolidayListCreateView.as_view(), name="hrms-holiday-list-create"),
    path("<int:company_id>/hrms/holidays/<int:pk>/", HolidayDetailView.as_view(), name="hrms-holiday-detail"),

    # Leave Types & Balances
    path("<int:company_id>/hrms/leave-types/", LeaveTypeListCreateView.as_view(), name="hrms-leavetype-list-create"),
    path("<int:company_id>/hrms/leave-types/<int:pk>/", LeaveTypeDetailView.as_view(), name="hrms-leavetype-detail"),
    path("<int:company_id>/hrms/leave-balances/", LeaveBalanceListView.as_view(), name="hrms-leave-balances"),
    path("<int:company_id>/hrms/leave-balances/adjust/", LeaveBalanceAdjustView.as_view(), name="hrms-leave-balance-adjust"),

    # Attendance
    path("<int:company_id>/hrms/attendance/", AttendanceListCreateView.as_view(), name="hrms-attendance-list-create"),
    path("<int:company_id>/hrms/attendance/bulk-mark/", AttendanceBulkMarkView.as_view(), name="hrms-attendance-bulk-mark"),
    path("<int:company_id>/hrms/attendance/check-in/", AttendanceCheckInView.as_view(), name="hrms-attendance-check-in"),
    path("<int:company_id>/hrms/attendance/check-out/", AttendanceCheckOutView.as_view(), name="hrms-attendance-check-out"),
    path("<int:company_id>/hrms/attendance/regularizations/", AttendanceRegularizationListCreateView.as_view(), name="hrms-regularization-list-create"),
    path("<int:company_id>/hrms/attendance/regularizations/<int:reg_id>/decision/", AttendanceRegularizationDecisionView.as_view(), name="hrms-regularization-decision"),
    path("<int:company_id>/hrms/attendance/<int:pk>/", AttendanceDetailView.as_view(), name="hrms-attendance-detail"),

    # Leave Requests
    path("<int:company_id>/hrms/leave-requests/", LeaveRequestListCreateView.as_view(), name="hrms-leaverequest-list-create"),
    path("<int:company_id>/hrms/leave-requests/<int:request_id>/decision/", LeaveRequestDecisionView.as_view(), name="hrms-leaverequest-decision"),
    path("<int:company_id>/hrms/leave-requests/<int:request_id>/cancel/", LeaveRequestCancelView.as_view(), name="hrms-leaverequest-cancel"),

    # Salary Structures
    path("<int:company_id>/hrms/salary-structures/", SalaryStructureListCreateView.as_view(), name="hrms-salarystructure-list-create"),
    path("<int:company_id>/hrms/salary-structures/<int:pk>/", SalaryStructureDetailView.as_view(), name="hrms-salarystructure-detail"),

    # Payroll
    path("<int:company_id>/hrms/payroll/runs/", PayrollRunListView.as_view(), name="hrms-payroll-run-list"),
    path("<int:company_id>/hrms/payroll/preview/", PayrollPreviewView.as_view(), name="hrms-payroll-preview"),
    path("<int:company_id>/hrms/payroll/records/", PayrollRecordListView.as_view(), name="hrms-payroll-record-list"),
    path("<int:company_id>/hrms/payroll/adjustment/", PayrollAdjustmentView.as_view(), name="hrms-payroll-adjustment"),
    path("<int:company_id>/hrms/payroll/process/", PayrollProcessView.as_view(), name="hrms-payroll-process"),
    path("<int:company_id>/hrms/payroll/approve/", PayrollApproveView.as_view(), name="hrms-payroll-approve"),
    path("<int:company_id>/hrms/payroll/revert/", PayrollRevertView.as_view(), name="hrms-payroll-revert"),
    path("<int:company_id>/hrms/payroll/mark-all-paid/", PayrollMarkAllPaidView.as_view(), name="hrms-payroll-mark-all-paid"),
    path("<int:company_id>/hrms/payroll/mark-paid/", PayrollMarkPaidView.as_view(), name="hrms-payroll-mark-paid"),
    path("<int:company_id>/hrms/payroll/mark-unpaid/", PayrollMarkUnpaidView.as_view(), name="hrms-payroll-mark-unpaid"),

    # Audit Logs
    path("<int:company_id>/hrms/audit-logs/", HrmsAuditLogListView.as_view(), name="hrms-audit-log-list"),
]
