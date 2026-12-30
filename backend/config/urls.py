from django.contrib import admin
from django.urls import include, path

from apps.permissions.views import MePageAccessView, PageAccessRegistryView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/page-access/registry/", PageAccessRegistryView.as_view(), name="page-access-registry"),
    path("api/v1/me/page-access/", MePageAccessView.as_view(), name="me-page-access"),
    path("api/v1/", include("apps.common.urls")),
    path("api/v1/", include("apps.catalog.urls")),
    path("api/v1/", include("apps.receiving.container_type_urls")),
    path("api/v1/", include("apps.material_imports.urls")),
    path("api/v1/", include("apps.quality.specification_urls")),
    path("api/v1/auth/", include("apps.authentication.urls")),
    path("api/v1/companies/", include("apps.batch_plans.urls")),
    path("api/v1/companies/", include("apps.batch_register.urls")),
    path("api/v1/companies/", include("apps.bmr.urls")),
    path("api/v1/bmr/", include("apps.bmr.urls")),
    path("api/v1/", include("apps.bmr.urls")),
    path("api/", include("apps.bmr.urls")),
    path("api/v1/companies/", include("apps.companies.urls")),
    path("api/v1/companies/", include("apps.customers.urls")),
    path("api/v1/companies/", include("apps.formula_imports.urls")),
    path("api/v1/companies/", include("apps.formulas.urls")),
    path("api/v1/companies/", include("apps.product_imports.urls")),
    path("api/v1/companies/", include("apps.products.urls")),
    path("api/v1/companies/", include("apps.purchasing.urls")),
    path("api/v1/companies/", include("apps.quotations.urls")),
    path("api/v1/companies/", include("apps.sales_orders.urls")),
    path("api/v1/companies/", include("apps.hrms.urls")),
    path("api/v1/permissions/", include("apps.permissions.urls")),
    path("api/v1/stores/", include("apps.stores.urls")),
    path("api/v1/stores/", include("apps.catalog.store_urls")),
    path("api/v1/stores/", include("apps.material_requisitions.urls")),
    path("api/v1/stores/", include("apps.purchasing.store_urls")),
    path("api/v1/stores/", include("apps.receiving.urls")),
    path("api/v1/stores/", include("apps.quality.urls")),
    path("api/v1/companies/", include("apps.quality.control_sample_urls")),
    path("api/v1/companies/", include("apps.quality.batch_quality_urls")),
    path("api/v1/companies/", include("apps.quality.document_urls")),
    path("api/v1/companies/", include("apps.quality.qc_slip_urls")),
    path("api/v1/qc/", include("apps.quality.qc_slip_urls")),
    path("api/v1/stores/", include("apps.stock_movements.urls")),
    path("api/v1/stores/", include("apps.store_preparation.urls")),
    path("api/v1/suppliers/", include("apps.suppliers.urls")),
    path("api/v1/users/", include("apps.users.urls")),
]

from django.conf import settings
from django.conf.urls.static import static

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

