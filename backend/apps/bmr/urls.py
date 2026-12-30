from django.urls import path
from .tally_views import LiveTallySalesView, TallySalesView, TallySalesEligibilityView, TallySettingsView
from .live_tally_views import LiveTallyView
from .invoice_lifecycle import InvoiceLifecycleView, InvoiceAuditView
from .scanned_invoices import ScanView
from .tally_history import History, AdjustmentReview
from .tally_education import EducationView, EducationSettings

from apps.bmr.views import (
    BMRForPlanView,
    BMRLineDetailView,
    BMRDocumentListCreateView,
    BMRDocumentDetailView,
    ProductionOrderStatusListCreateView,
    ProductionOrderStatusDetailView,
    ProductionOrderQaReleaseView,
    OrderSendToRecordsActionView,
    OrderDispatchActionView,
    OrderDispatchConfirmActionView,
    OrderReturnToProductionActionView,
    OrderBackToCoaActionView,
    RecordsOrderListView,
    DispatchTrackingListView,
    DispatchRecordListView,
    InvoiceHistoryView,
    RevisionHistoryView,
    OrderDocumentDetailView,
    OrderDocumentSaveView,
    OrderDocumentUploadView,
)

urlpatterns = [
    path("<int:company_id>/invoice-management/<int:document_id>/", InvoiceLifecycleView.as_view(), name="invoice-management"),
    path("<int:company_id>/invoice-audit/", InvoiceAuditView.as_view(), name="invoice-audit"),
    path("<int:company_id>/live-tally/vouchers/<int:master_id>/", LiveTallyView.as_view(),
         {"resource": "vouchers"}, name="live-tally-voucher"),
    path("<int:company_id>/live-tally/<str:resource>/", LiveTallyView.as_view(), name="live-tally"),
    path("<int:company_id>/tally-education/", EducationView.as_view(), name="tally-education"),
    path("<int:company_id>/tally-education-settings/", EducationSettings.as_view(), name="tally-education-settings"),
    path("<int:company_id>/tally-history/", History.as_view(), name="tally-history"),
    path("<int:company_id>/tally-review/", AdjustmentReview.as_view(), name="tally-review"),
    path("<int:company_id>/invoice-scanner/", ScanView.as_view(), name="invoice-scanner"),
    path("<int:company_id>/tally-settings/", TallySettingsView.as_view(), name="tally-settings"),
    path("<int:company_id>/tally-sales/", TallySalesView.as_view(), name="tally-sales"),
    path("<int:company_id>/live-tally-sales/", LiveTallySalesView.as_view(), name="live-tally-sales"),
    path("<int:company_id>/tally-sales/eligibility/<int:document_id>/",
         TallySalesEligibilityView.as_view(), name="tally-sales-eligibility"),
    path("<int:company_id>/revisions/<str:kind>/<int:document_id>/", RevisionHistoryView.as_view(), name="document-revisions"),
    path("<int:company_id>/invoice-history/", InvoiceHistoryView.as_view(), name="invoice-history"),
    path("<int:company_id>/invoice-history/<int:document_id>/", InvoiceHistoryView.as_view(), name="invoice-history-detail"),
    path("<int:company_id>/batch-plans/<int:plan_id>/bmr/", BMRForPlanView.as_view(), name="bmr-for-plan"),
    path(
        "<int:company_id>/bmr/<int:bmr_id>/lines/<int:line_id>/",
        BMRLineDetailView.as_view(),
        name="bmr-line-detail",
    ),
    # BMR Documents
    path(
        "<int:company_id>/bmr-documents/",
        BMRDocumentListCreateView.as_view(),
        name="bmr-document-list-create",
    ),
    path(
        "<int:company_id>/bmr-documents/<str:order_id>/",
        BMRDocumentDetailView.as_view(),
        name="bmr-document-detail",
    ),
    path(
        "bmr-documents/",
        BMRDocumentListCreateView.as_view(),
        name="bmr-document-list-create-general",
    ),
    path(
        "bmr-documents/<str:order_id>/",
        BMRDocumentDetailView.as_view(),
        name="bmr-document-detail-general",
    ),
    # Production Order Statuses
    path(
        "<int:company_id>/production-statuses/",
        ProductionOrderStatusListCreateView.as_view(),
        name="production-status-list-create",
    ),
    path(
        "<int:company_id>/production-statuses/<str:order_id>/",
        ProductionOrderStatusDetailView.as_view(),
        name="production-status-detail",
    ),
    path(
        "<int:company_id>/production-statuses/<str:order_id>/qa-release/",
        ProductionOrderQaReleaseView.as_view(),
        name="production-status-qa-release",
    ),
    path(
        "production-statuses/",
        ProductionOrderStatusListCreateView.as_view(),
        name="production-status-list-create-general",
    ),
    path(
        "production-statuses/<str:order_id>/",
        ProductionOrderStatusDetailView.as_view(),
        name="production-status-detail-general",
    ),
    # Order Dispatch & Records Actions
    path(
        "<int:company_id>/orders/<str:order_id>/send-to-records/",
        OrderSendToRecordsActionView.as_view(),
        name="order-send-to-records",
    ),
    path(
        "orders/<str:order_id>/send-to-records/",
        OrderSendToRecordsActionView.as_view(),
        name="order-send-to-records-general",
    ),
    path(
        "<int:company_id>/orders/<str:order_id>/dispatch-confirm/",
        OrderDispatchConfirmActionView.as_view(),
        name="order-dispatch-confirm",
    ),
    path(
        "orders/<str:order_id>/dispatch-confirm/",
        OrderDispatchConfirmActionView.as_view(),
        name="order-dispatch-confirm-general",
    ),
    path(
        "<int:company_id>/orders/<str:order_id>/dispatch/",
        OrderDispatchActionView.as_view(),
        name="order-dispatch",
    ),
    path(
        "orders/<str:order_id>/dispatch/",
        OrderDispatchActionView.as_view(),
        name="order-dispatch-general",
    ),
    path(
        "<int:company_id>/orders/<str:order_id>/return-to-production/",
        OrderReturnToProductionActionView.as_view(),
        name="order-return-to-production",
    ),
    path(
        "orders/<str:order_id>/return-to-production/",
        OrderReturnToProductionActionView.as_view(),
        name="order-return-to-production-general",
    ),
    path(
        "<int:company_id>/orders/<str:order_id>/back-to-coa/",
        OrderBackToCoaActionView.as_view(),
        name="order-back-to-coa",
    ),
    path(
        "orders/<str:order_id>/back-to-coa/",
        OrderBackToCoaActionView.as_view(),
        name="order-back-to-coa-general",
    ),
    # Records & Dispatch List Endpoints
    path(
        "<int:company_id>/records/",
        RecordsOrderListView.as_view(),
        name="records-order-list",
    ),
    path(
        "records/",
        RecordsOrderListView.as_view(),
        name="records-order-list-general",
    ),
    path(
        "<int:company_id>/dispatch/tracking/",
        DispatchTrackingListView.as_view(),
        name="dispatch-tracking-list",
    ),
    path(
        "dispatch/tracking/",
        DispatchTrackingListView.as_view(),
        name="dispatch-tracking-list-general",
    ),
    path(
        "<int:company_id>/dispatch/records/",
        DispatchRecordListView.as_view(),
        name="dispatch-record-list",
    ),
    path(
        "dispatch/records/",
        DispatchRecordListView.as_view(),
        name="dispatch-record-list-general",
    ),
    path(
        "<int:company_id>/dispatch/",
        RecordsOrderListView.as_view(),
        name="dispatch-order-list",
    ),
    path(
        "dispatch/",
        RecordsOrderListView.as_view(),
        name="dispatch-order-list-general",
    ),
    # Order Documents (Attachments 1-6, BMR, COA, Invoice)
    path(
        "<int:company_id>/orders/<str:order_id>/documents/<str:doc_type>/",
        OrderDocumentDetailView.as_view(),
        name="order-document-detail",
    ),
    path(
        "orders/<str:order_id>/documents/<str:doc_type>/",
        OrderDocumentDetailView.as_view(),
        name="order-document-detail-general",
    ),
    path(
        "<int:company_id>/orders/<str:order_id>/documents/",
        OrderDocumentSaveView.as_view(),
        name="order-document-save",
    ),
    path(
        "orders/<str:order_id>/documents/",
        OrderDocumentSaveView.as_view(),
        name="order-document-save-general",
    ),
    path(
        "<int:company_id>/orders/<str:order_id>/upload/",
        OrderDocumentUploadView.as_view(),
        name="order-document-upload",
    ),
]
