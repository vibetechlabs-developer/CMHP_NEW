"""Single source of truth for CMHP ERP page registry, role catalog, and default ticks."""

ROLES = [
    {"code": "ADMIN", "label": "Admin"},
    {"code": "GENERAL_MANAGER", "label": "General Manager"},
    {"code": "STORE_MANAGER", "label": "Store Manager"},
    {"code": "QA", "label": "QA"},
    {"code": "QC", "label": "QC"},
    {"code": "PRODUCTION", "label": "Production"},
    {"code": "HR", "label": "HR"},
]

ROLE_CODES = tuple(r["code"] for r in ROLES)
ROLE_LABELS = {r["code"]: r["label"] for r in ROLES}

LEGACY_ROLE_MAP = {
    "SUPER_ADMIN": "ADMIN",
    "MANAGEMENT": "GENERAL_MANAGER",
    "STORES_MANAGER": "STORE_MANAGER",
    "HR_ADMINISTRATOR": "HR",
    "HR_MANAGER": "HR",
    "QA_ROLE": "QA",
    "QC_ROLE": "QC",
    "STORE_QC": "QC",
}


def map_legacy_role(role_code):
    code = (role_code or "").strip().upper()
    if code in ROLE_CODES:
        return code
    return LEGACY_ROLE_MAP.get(code, "")

GROUPS = [
    {"key": "core_erp", "label": "Core ERP"},
    {"key": "common_inventory", "label": "Common Inventory"},
    {"key": "hrms", "label": "HRMS"},
]

INVENTORY_PAGE_KEYS = (
    "inventory_stock",
    "materials_suppliers",
    "purchasing",
    "issue_return",
    "batch_planning",
    "control_samples",
)

PAGES = [
    # ── Core ERP (11) ────────────────────────────────────────────────────────
    {
        "key": "dashboard",
        "label": "Dashboard",
        "group": "core_erp",
        "routes": ["/dashboard"],
        "display_route": "/dashboard",
        "view_codes": [],
        "edit_codes": [],
        "helper_text": "",
    },
    {
        "key": "products",
        "label": "Products & Formulas",
        "group": "core_erp",
        "routes": ["/products", "/products/:companyId/:productId/formulas", "/inventory/products"],
        "display_route": "/products, /formulas",
        "view_codes": ["products.view", "formulas.view"],
        "edit_codes": [
            "products.create",
            "products.edit",
            "products.activate",
            "products.deactivate",
            "products.delete",
            "products.import",
            "formulas.create",
            "formulas.edit",
            "formulas.submit",
            "formulas.approve",
            "formulas.import",
        ],
        "helper_text": "",
    },
    {
        "key": "customers",
        "label": "Customer Management",
        "group": "core_erp",
        "routes": ["/customer-management"],
        "display_route": "/customer-management",
        "view_codes": ["customers.view"],
        "edit_codes": [
            "customers.create",
            "customers.edit",
            "customers.activate",
            "customers.deactivate",
            "customers.delete",
        ],
        "helper_text": "",
    },
    {
        "key": "orders",
        "label": "Sales Orders",
        "group": "core_erp",
        "routes": ["/orders"],
        "display_route": "/orders",
        "view_codes": ["sales_orders.view", "quotations.view"],
        "edit_codes": [
            "sales_orders.create",
            "sales_orders.edit",
            "sales_orders.confirm",
            "sales_orders.delete",
            "quotations.create",
            "quotations.edit",
        ],
        "helper_text": "",
    },
    {
        "key": "production",
        "label": "Production & BMR",
        "group": "core_erp",
        "routes": ["/production", "/production/bmr", "/production/bmr/:orderId"],
        "display_route": "/production, /production/bmr/*",
        "view_codes": ["bmr.view", "batch_plans.view", "formulas.view", "sales_orders.view"],
        "edit_codes": [
            "bmr.create",
            "bmr.edit",
            "production.packaging_complete",
            "batch_plans.create",
            "batch_plans.edit",
            "batch_plans.allocate_number",
            "batch_plans.printing_edit",
        ],
        "helper_text": "",
    },
    {
        "key": "quality_assurance",
        "label": "Quality Assurance",
        "group": "core_erp",
        "routes": ["/quality"],
        "display_route": "/quality",
        "view_codes": [
            "batch_quality.view",
            "finished_goods.view",
            "formulas.view",
            "material_requisitions.view",
        ],
        "edit_codes": [
            "batch_quality.qa_release",
            "batch_quality.coa_record",
            "batch_quality.packaging_qa",
            "batch_quality.coa_generate",
            "batch_quality.coa_approve",
            "finished_goods.post",
            "finished_goods.reverse",
            "formulas.approve",
        ],
        "helper_text": "",
    },
    {
        "key": "quality_control",
        "label": "Quality Control",
        "group": "core_erp",
        "routes": ["/material-qc", "/qc", "/qc/view/:orderId"],
        "display_route": "/material-qc, /qc",
        "view_codes": [
            "batch_quality.view",
            "finished_goods.view",
            "incoming_qc.view",
            "stock.view",
            "shared_catalog.view",
        ],
        "edit_codes": [
            "batch_quality.qc_decide",
            "batch_quality.coa_record",
            "batch_quality.coa_generate",
            "incoming_qc.create",
            "incoming_qc.edit",
            "incoming_qc.submit",
            "incoming_qc.cancel",
            "incoming_qc.decide",
        ],
        "helper_text": "",
    },
    {
        "key": "records",
        "label": "Records",
        "group": "core_erp",
        "routes": ["/records"],
        "display_route": "/records",
        "view_codes": [],
        "edit_codes": [],
        "helper_text": "",
    },
    {
        "key": "invoices",
        "label": "Invoicing",
        "group": "core_erp",
        "routes": [
            "/invoices",
            "/invoices/new",
            "/invoices/view/:id",
            "/invoices/:id",
            "/production/invoice/:orderId",
        ],
        "display_route": "/invoices, /production/invoice/*",
        "view_codes": [],
        "edit_codes": [],
        "helper_text": "",
    },
    {
        "key": "live_tally",
        "label": "Live Tally",
        "group": "core_erp",
        "routes": ["/live-tally"],
        "display_route": "/live-tally",
        "view_codes": [],
        "edit_codes": [],
        "helper_text": "Read-only access to live Tally reports.",
    },
    {
        "key": "dispatch",
        "label": "Dispatch",
        "group": "core_erp",
        "routes": ["/dispatch"],
        "display_route": "/dispatch",
        "view_codes": [],
        "edit_codes": [],
        "helper_text": "",
    },
    {
        "key": "user_management",
        "label": "User Management",
        "group": "core_erp",
        "routes": ["/companies"],
        "display_route": "/companies",
        "view_codes": [],
        "edit_codes": [],
        "helper_text": "",
    },
    # ── Common Inventory (6) ─────────────────────────────────────────────────
    {
        "key": "inventory_stock",
        "label": "Inventory Dashboard / Stock & Lots",
        "group": "common_inventory",
        "routes": ["/inventory", "/inventory/stock"],
        "display_route": "/inventory, /inventory/stock",
        "view_codes": [
            "shared_store.view",
            "stock.view",
            "storage_locations.view",
            "shared_catalog.view",
        ],
        "edit_codes": ["materials.manage_reorder_level"],
        "helper_text": "",
    },
    {
        "key": "materials_suppliers",
        "label": "Material Master & Suppliers",
        "group": "common_inventory",
        "routes": ["/inventory/materials", "/inventory/materials/:id", "/inventory/suppliers"],
        "display_route": "/inventory/materials, /inventory/suppliers",
        "view_codes": ["shared_catalog.view", "shared_store.view", "stock.view"],
        "edit_codes": ["materials.manage_reorder_level"],
        "helper_text": "",
    },
    {
        "key": "purchasing",
        "label": "Purchasing",
        "group": "common_inventory",
        "routes": ["/inventory/orders"],
        "display_route": "/inventory/orders",
        "view_codes": [
            "purchase_requests.view",
            "purchase_orders.view",
            "receiving.view",
            "shared_catalog.view",
            "shared_store.view",
            "storage_locations.view",
        ],
        "edit_codes": [
            "purchase_requests.create",
            "purchase_requests.edit",
            "purchase_requests.submit",
            "purchase_requests.approve",
            "purchase_requests.cancel",
            "purchase_requests.cancel_pending",
            "purchase_orders.create",
            "purchase_orders.edit",
            "purchase_orders.issue",
            "purchase_orders.cancel",
            "receiving.create",
            "receiving.edit",
            "receiving.post",
            "receiving.cancel",
        ],
        "helper_text": "",
    },
    {
        "key": "issue_return",
        "label": "Material Issue / Return to Production",
        "group": "common_inventory",
        "routes": ["/inventory/issue-return"],
        "display_route": "/inventory/issue-return",
        "view_codes": [
            "stock_issue.view",
            "store_preparation.view",
            "material_requisitions.view",
            "stock.view",
            "shared_catalog.view",
            "shared_store.view",
        ],
        "edit_codes": [
            "stock_issue.create",
            "stock_issue.edit",
            "stock_issue.post",
            "stock_issue.cancel",
            "store_preparation.create",
            "store_preparation.edit",
            "material_requisitions.create",
            "material_requisitions.edit",
            "material_requisitions.submit",
            "material_requisitions.approve",
            "material_requisitions.revise",
        ],
        "helper_text": "",
    },
    {
        "key": "batch_planning",
        "label": "Batch Planning",
        "group": "common_inventory",
        "routes": ["/inventory/batch-planning"],
        "display_route": "/inventory/batch-planning",
        "view_codes": [
            "batch_plans.view",
            "bmr.view",
            "formulas.view",
            "sales_orders.view",
            "material_requisitions.view",
            "store_preparation.view",
        ],
        "edit_codes": [
            "batch_plans.create",
            "batch_plans.edit",
            "batch_plans.allocate_number",
            "batch_plans.printing_edit",
            "bmr.create",
            "bmr.edit",
            "material_requisitions.create",
            "material_requisitions.edit",
            "material_requisitions.submit",
        ],
        "helper_text": "",
    },
    {
        "key": "control_samples",
        "label": "Control Samples",
        "group": "common_inventory",
        "routes": ["/inventory/control-samples"],
        "display_route": "/inventory/control-samples",
        "view_codes": ["control_samples.view"],
        "edit_codes": [
            "control_samples.create",
            "control_samples.edit",
            "control_samples.dispose",
        ],
        "helper_text": "",
    },
    # ── HRMS (9) ─────────────────────────────────────────────────────────────
    {
        "key": "hr_dashboard",
        "label": "HR Dashboard",
        "group": "hrms",
        "routes": ["/hrms"],
        "display_route": "/hrms",
        "view_codes": [],
        "edit_codes": [],
        "helper_text": "",
    },
    {
        "key": "employees",
        "label": "Employees Directory",
        "group": "hrms",
        "routes": ["/hrms/employees"],
        "display_route": "/hrms/employees",
        "view_codes": [],
        "edit_codes": [],
        "helper_text": "",
    },
    {
        "key": "attendance",
        "label": "Attendance",
        "group": "hrms",
        "routes": ["/hrms/attendance"],
        "display_route": "/hrms/attendance",
        "view_codes": [],
        "edit_codes": [],
        "helper_text": "View = own only · Edit = manage team",
    },
    {
        "key": "leave",
        "label": "Leave",
        "group": "hrms",
        "routes": ["/hrms/leave"],
        "display_route": "/hrms/leave",
        "view_codes": [],
        "edit_codes": [],
        "helper_text": "View = own only · Edit = manage team",
    },
    {
        "key": "holidays_shifts",
        "label": "Holidays & Shifts",
        "group": "hrms",
        "routes": ["/hrms/holidays", "/hrms/shifts"],
        "display_route": "/hrms/holidays, /hrms/shifts",
        "view_codes": [],
        "edit_codes": [],
        "helper_text": "",
    },
    {
        "key": "designations",
        "label": "Designations",
        "group": "hrms",
        "routes": ["/hrms/designations"],
        "display_route": "/hrms/designations",
        "view_codes": [],
        "edit_codes": [],
        "helper_text": "",
    },
    {
        "key": "payroll",
        "label": "Payroll & Salary History",
        "group": "hrms",
        "routes": ["/hrms/payroll", "/hrms/salary-history"],
        "display_route": "/hrms/payroll, /hrms/salary-history",
        "view_codes": [],
        "edit_codes": [],
        "helper_text": "",
    },
    {
        "key": "hr_reports_audit",
        "label": "HR Reports & Audit Logs",
        "group": "hrms",
        "routes": ["/hrms/reports", "/hrms/audit-log"],
        "display_route": "/hrms/reports, /hrms/audit-log",
        "view_codes": [],
        "edit_codes": [],
        "helper_text": "",
    },
    {
        "key": "self_service",
        "label": "My Salary & Self-Service",
        "group": "hrms",
        "routes": ["/hrms/my-salary"],
        "display_route": "/hrms/my-salary",
        "view_codes": [],
        "edit_codes": [],
        "helper_text": "",
    },
]

PAGE_MAP = {page["key"]: page for page in PAGES}
ALL_PAGE_KEYS = tuple(page["key"] for page in PAGES)

# Compact role matrix matching CMHP_Role_wise_Access_Plan_v2.pdf (E=edit, V=view, -=none)
_MATRIX_ROWS = {
    # page:              (ADMIN,  GM,     STORE_MGR, QA,    QC,    PROD,   HR)
    "dashboard":           ("E",  "V",    "V",       "V",   "V",   "V",    "V"),
    "products":            ("E",  "V",    "E",       "E",   "V",   "V",    "-"),
    "customers":           ("E",  "V",    "V",       "V",   "V",   "V",    "-"),
    "orders":              ("E",  "E",    "V",       "V",   "V",   "V",    "-"),
    "production":          ("E",  "V",    "E",       "E",   "V",   "E",    "-"),
    "quality_assurance":   ("E",  "V",    "V",       "E",   "V",   "V",    "-"),
    "quality_control":     ("E",  "V",    "V",       "V",   "E",   "V",    "-"),
    "records":             ("E",  "E",    "V",       "V",   "V",   "V",    "-"),
    "invoices":            ("E",  "E",    "V",       "V",   "V",   "V",    "-"),
    "live_tally":          ("V",  "V",    "-",       "-",   "-",   "-",    "-"),
    "dispatch":            ("E",  "E",    "V",       "V",   "V",   "V",    "-"),
    "user_management":     ("E",  "E",    "-",       "-",   "-",   "-",    "E"),
    "inventory_stock":     ("E",  "V",    "E",       "V",   "V",   "V",    "-"),
    "materials_suppliers": ("E",  "V",    "E",       "V",   "V",   "V",    "-"),
    "purchasing":          ("E",  "V",    "E",       "V",   "V",   "V",    "-"),
    "issue_return":        ("E",  "V",    "E",       "V",   "V",   "V",    "-"),
    "batch_planning":      ("E",  "V",    "E",       "E",   "V",   "E",    "-"),
    "control_samples":     ("E",  "V",    "V",       "E",   "E",   "V",    "-"),
    "hr_dashboard":        ("E",  "E",    "-",       "-",   "-",   "-",    "E"),
    "employees":           ("E",  "E",    "-",       "-",   "-",   "-",    "E"),
    "attendance":          ("E",  "E",    "V",       "V",   "V",   "V",    "E"),
    "leave":               ("E",  "E",    "V",       "V",   "V",   "V",    "E"),
    "holidays_shifts":     ("E",  "E",    "V",       "V",   "V",   "V",    "E"),
    "designations":        ("E",  "E",    "-",       "-",   "-",   "-",    "E"),
    "payroll":             ("E",  "E",    "-",       "-",   "-",   "-",    "E"),
    "hr_reports_audit":    ("E",  "E",    "-",       "-",   "-",   "-",    "E"),
    "self_service":        ("V",  "V",    "V",       "V",   "V",   "V",    "V"),
}

_LEVEL_MAP = {"E": "edit", "V": "view", "-": "none"}

ROLE_DEFAULTS = {
    role_code: {
        page_key: _LEVEL_MAP[levels[idx]]
        for page_key, levels in _MATRIX_ROWS.items()
    }
    for idx, role_code in enumerate(ROLE_CODES)
}

FALLBACK_DEFAULTS = {
    page_key: ("view" if page_key in ("dashboard", "self_service") else "none")
    for page_key in ALL_PAGE_KEYS
}


def get_role_defaults(role_code):
    """Return a fresh dict of default page access levels for `role_code`."""
    code = (role_code or "").strip().upper()
    if code in ROLE_DEFAULTS:
        return dict(ROLE_DEFAULTS[code])
    return dict(FALLBACK_DEFAULTS)
