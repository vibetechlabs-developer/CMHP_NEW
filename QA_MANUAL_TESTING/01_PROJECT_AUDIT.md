# CMHP project audit — Stage A

Source baseline: master at cc0f555. This is an offline registry and source review. No database, browser, migration, or test run was performed.

React/Vite routes enter through frontend-junior/src/routes/AppRoutes.jsx. Inventory dispatches subsections inside its shared route. Django mounts company, store, authentication, and permissions APIs in backend/config/urls.py. ProtectedRoute enforces workspace navigation. Django views independently enforce company/store permissions. Do not infer access from a visible button.

Backend model flags below describe storage, not required serializer inputs. Read each listed view and its serializer for write-only fields and conditional business validation.

108 objects imported automatically (use -v 2 for details).

## Registry snapshot: 729 patterns, 101 project models
Methods shown are explicit handlers. Aliases and admin patterns are included. Serializer rules selected dynamically require view inspection.
~~~text
admin/ | [] | django.contrib.admin.sites.index | dynamic or none
admin/login/ | [] | django.contrib.admin.sites.login | dynamic or none
admin/logout/ | [] | django.contrib.admin.sites.logout | dynamic or none
admin/password_change/ | [] | django.contrib.admin.sites.password_change | dynamic or none
admin/password_change/done/ | [] | django.contrib.admin.sites.password_change_done | dynamic or none
admin/autocomplete/ | [] | django.contrib.admin.sites.autocomplete_view | dynamic or none
admin/jsi18n/ | [] | django.contrib.admin.sites.i18n_javascript | dynamic or none
admin/r/<path:content_type_id>/<path:object_id>/ | [] | django.contrib.contenttypes.views.shortcut | dynamic or none
admin/auth/group/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/auth/group/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/auth/group/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/auth/group/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/auth/group/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/auth/group/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/token_blacklist/outstandingtoken/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/token_blacklist/outstandingtoken/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/token_blacklist/outstandingtoken/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/token_blacklist/outstandingtoken/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/token_blacklist/outstandingtoken/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/token_blacklist/outstandingtoken/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/token_blacklist/blacklistedtoken/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/token_blacklist/blacklistedtoken/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/token_blacklist/blacklistedtoken/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/token_blacklist/blacklistedtoken/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/token_blacklist/blacklistedtoken/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/token_blacklist/blacklistedtoken/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/companies/company/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/companies/company/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/companies/company/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/companies/company/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/companies/company/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/companies/company/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/companies/companymembership/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/companies/companymembership/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/companies/companymembership/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/companies/companymembership/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/companies/companymembership/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/companies/companymembership/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/audit/auditlog/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/audit/auditlog/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/audit/auditlog/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/audit/auditlog/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/audit/auditlog/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/audit/auditlog/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/batch_plans/batchplan/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/batch_plans/batchplan/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/batch_plans/batchplan/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/batch_plans/batchplan/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/batch_plans/batchplan/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/batch_plans/batchplan/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/batch_plans/batchnumberallocation/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/batch_plans/batchnumberallocation/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/batch_plans/batchnumberallocation/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/batch_plans/batchnumberallocation/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/batch_plans/batchnumberallocation/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/batch_plans/batchnumberallocation/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/batch_plans/batchnumbersequencecounter/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/batch_plans/batchnumbersequencecounter/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/batch_plans/batchnumbersequencecounter/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/batch_plans/batchnumbersequencecounter/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/batch_plans/batchnumbersequencecounter/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/batch_plans/batchnumbersequencecounter/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/catalog/unitofmeasure/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/catalog/unitofmeasure/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/catalog/unitofmeasure/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/catalog/unitofmeasure/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/catalog/unitofmeasure/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/catalog/unitofmeasure/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/catalog/materialcategory/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/catalog/materialcategory/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/catalog/materialcategory/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/catalog/materialcategory/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/catalog/materialcategory/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/catalog/materialcategory/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/catalog/material/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/catalog/material/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/catalog/material/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/catalog/material/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/catalog/material/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/catalog/material/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/customers/customer/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/customers/customer/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/customers/customer/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/customers/customer/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/customers/customer/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/customers/customer/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/formula_imports/formulaimportbatch/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/formula_imports/formulaimportbatch/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/formula_imports/formulaimportbatch/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/formula_imports/formulaimportbatch/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/formula_imports/formulaimportbatch/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/formula_imports/formulaimportbatch/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/formula_imports/formulaimportgroup/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/formula_imports/formulaimportgroup/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/formula_imports/formulaimportgroup/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/formula_imports/formulaimportgroup/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/formula_imports/formulaimportgroup/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/formula_imports/formulaimportgroup/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/formulas/formula/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/formulas/formula/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/formulas/formula/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/formulas/formula/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/formulas/formula/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/formulas/formula/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/formulas/formularevision/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/formulas/formularevision/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/formulas/formularevision/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/formulas/formularevision/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/formulas/formularevision/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/formulas/formularevision/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/formulas/formulaline/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/formulas/formulaline/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/formulas/formulaline/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/formulas/formulaline/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/formulas/formulaline/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/formulas/formulaline/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/formulas/formularevisioncontributor/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/formulas/formularevisioncontributor/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/formulas/formularevisioncontributor/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/formulas/formularevisioncontributor/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/formulas/formularevisioncontributor/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/formulas/formularevisioncontributor/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/formulas/formulaapprovalpolicy/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/formulas/formulaapprovalpolicy/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/formulas/formulaapprovalpolicy/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/formulas/formulaapprovalpolicy/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/formulas/formulaapprovalpolicy/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/formulas/formulaapprovalpolicy/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/stores/sharedstore/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/stores/sharedstore/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/stores/sharedstore/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/stores/sharedstore/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/stores/sharedstore/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/stores/sharedstore/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/stores/storemembership/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/stores/storemembership/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/stores/storemembership/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/stores/storemembership/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/stores/storemembership/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/stores/storemembership/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/stores/storagelocation/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/stores/storagelocation/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/stores/storagelocation/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/stores/storagelocation/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/stores/storagelocation/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/stores/storagelocation/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/material_imports/materialimportbatch/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/material_imports/materialimportbatch/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/material_imports/materialimportbatch/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/material_imports/materialimportbatch/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/material_imports/materialimportbatch/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/material_imports/materialimportbatch/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/material_requisitions/materialrequisition/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/material_requisitions/materialrequisition/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/material_requisitions/materialrequisition/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/material_requisitions/materialrequisition/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/material_requisitions/materialrequisition/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/material_requisitions/materialrequisition/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/material_requisitions/materialrequisitionround/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/material_requisitions/materialrequisitionround/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/material_requisitions/materialrequisitionround/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/material_requisitions/materialrequisitionround/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/material_requisitions/materialrequisitionround/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/material_requisitions/materialrequisitionround/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/material_requisitions/materialrequisitionroundline/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/material_requisitions/materialrequisitionroundline/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/material_requisitions/materialrequisitionroundline/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/material_requisitions/materialrequisitionroundline/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/material_requisitions/materialrequisitionroundline/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/material_requisitions/materialrequisitionroundline/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/permissions/permissiondefinition/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/permissions/permissiondefinition/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/permissions/permissiondefinition/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/permissions/permissiondefinition/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/permissions/permissiondefinition/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/permissions/permissiondefinition/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/permissions/companyrole/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/permissions/companyrole/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/permissions/companyrole/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/permissions/companyrole/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/permissions/companyrole/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/permissions/companyrole/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/permissions/storerole/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/permissions/storerole/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/permissions/storerole/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/permissions/storerole/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/permissions/storerole/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/permissions/storerole/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/permissions/storeroleassignment/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/permissions/storeroleassignment/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/permissions/storeroleassignment/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/permissions/storeroleassignment/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/permissions/storeroleassignment/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/permissions/storeroleassignment/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/permissions/membershiprole/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/permissions/membershiprole/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/permissions/membershiprole/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/permissions/membershiprole/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/permissions/membershiprole/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/permissions/membershiprole/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/product_imports/productimportbatch/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/product_imports/productimportbatch/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/product_imports/productimportbatch/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/product_imports/productimportbatch/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/product_imports/productimportbatch/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/product_imports/productimportbatch/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/products/product/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/products/product/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/products/product/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/products/product/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/products/product/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/products/product/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/purchasing/purchaserequest/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/purchasing/purchaserequest/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/purchasing/purchaserequest/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/purchasing/purchaserequest/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/purchasing/purchaserequest/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/purchasing/purchaserequest/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/purchasing/purchaserequestapprovalround/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/purchasing/purchaserequestapprovalround/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/purchasing/purchaserequestapprovalround/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/purchasing/purchaserequestapprovalround/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/purchasing/purchaserequestapprovalround/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/purchasing/purchaserequestapprovalround/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/purchasing/purchaserequestapproval/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/purchasing/purchaserequestapproval/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/purchasing/purchaserequestapproval/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/purchasing/purchaserequestapproval/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/purchasing/purchaserequestapproval/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/purchasing/purchaserequestapproval/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/purchasing/purchaseorder/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/purchasing/purchaseorder/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/purchasing/purchaseorder/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/purchasing/purchaseorder/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/purchasing/purchaseorder/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/purchasing/purchaseorder/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/purchasing/purchaseorderissuesnapshot/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/purchasing/purchaseorderissuesnapshot/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/purchasing/purchaseorderissuesnapshot/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/purchasing/purchaseorderissuesnapshot/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/purchasing/purchaseorderissuesnapshot/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/purchasing/purchaseorderissuesnapshot/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/quality/incominginspection/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/quality/incominginspection/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/quality/incominginspection/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/quality/incominginspection/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/quality/incominginspection/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/quality/incominginspection/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/quality/materialspecificationversion/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/quality/materialspecificationversion/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/quality/materialspecificationversion/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/quality/materialspecificationversion/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/quality/materialspecificationversion/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/quality/materialspecificationversion/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/quality/materialspecification/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/quality/materialspecification/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/quality/materialspecification/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/quality/materialspecification/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/quality/materialspecification/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/quality/materialspecification/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/quotations/quotation/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/quotations/quotation/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/quotations/quotation/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/quotations/quotation/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/quotations/quotation/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/quotations/quotation/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/quotations/quotationline/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/quotations/quotationline/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/quotations/quotationline/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/quotations/quotationline/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/quotations/quotationline/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/quotations/quotationline/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/receiving/containertype/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/receiving/containertype/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/receiving/containertype/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/receiving/containertype/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/receiving/containertype/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/receiving/containertype/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/receiving/goodsreceipt/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/receiving/goodsreceipt/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/receiving/goodsreceipt/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/receiving/goodsreceipt/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/receiving/goodsreceipt/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/receiving/goodsreceipt/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/sales_orders/salesorder/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/sales_orders/salesorder/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/sales_orders/salesorder/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/sales_orders/salesorder/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/sales_orders/salesorder/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/sales_orders/salesorder/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/sales_orders/salesorderline/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/sales_orders/salesorderline/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/sales_orders/salesorderline/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/sales_orders/salesorderline/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/sales_orders/salesorderline/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/sales_orders/salesorderline/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/sales_orders/salesorderconfirmationpolicy/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/sales_orders/salesorderconfirmationpolicy/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/sales_orders/salesorderconfirmationpolicy/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/sales_orders/salesorderconfirmationpolicy/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/sales_orders/salesorderconfirmationpolicy/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/sales_orders/salesorderconfirmationpolicy/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/stock_movements/stockmovement/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/stock_movements/stockmovement/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/stock_movements/stockmovement/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/stock_movements/stockmovement/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/stock_movements/stockmovement/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/stock_movements/stockmovement/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/stock_movements/materialissue/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/stock_movements/materialissue/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/stock_movements/materialissue/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/stock_movements/materialissue/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/stock_movements/materialissue/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/stock_movements/materialissue/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/stock_movements/materialissuemovement/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/stock_movements/materialissuemovement/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/stock_movements/materialissuemovement/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/stock_movements/materialissuemovement/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/stock_movements/materialissuemovement/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/stock_movements/materialissuemovement/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/store_preparation/storepreparation/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/store_preparation/storepreparation/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/store_preparation/storepreparation/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/store_preparation/storepreparation/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/store_preparation/storepreparation/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/store_preparation/storepreparation/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/suppliers/supplier/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/suppliers/supplier/add/ | [] | django.contrib.admin.options.add_view | dynamic or none
admin/suppliers/supplier/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/suppliers/supplier/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/suppliers/supplier/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/suppliers/supplier/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/users/user/<id>/password/ | [] | django.contrib.auth.admin.user_change_password | dynamic or none
admin/users/user/ | [] | django.contrib.admin.options.changelist_view | dynamic or none
admin/users/user/add/ | [] | django.contrib.auth.admin.add_view | dynamic or none
admin/users/user/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | dynamic or none
admin/users/user/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | dynamic or none
admin/users/user/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | dynamic or none
admin/users/user/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | dynamic or none
admin/^(?P<app_label>auth|token_blacklist|companies|audit|batch_plans|catalog|customers|formula_imports|formulas|stores|material_imports|material_requisitions|permissions|product_imports|products|purchasing|quality|quotations|receiving|sales_orders|stock_movements|store_preparation|suppliers|users)/$ | [] | django.contrib.admin.sites.app_index | dynamic or none
admin/(?P<url>.*)$ | [] | django.contrib.admin.sites.catch_all_view | dynamic or none
api/v1/health/ | ['GET'] | apps.common.views.health | dynamic or none
api/v1/units/ | ['GET', 'POST'] | apps.catalog.views.UnitOfMeasureListCreateView | dynamic or none
api/v1/product-types/ | ['GET', 'POST'] | apps.catalog.views.ProductTypeListCreateView | dynamic or none
api/v1/product-types/<int:product_type_id>/ | ['PATCH'] | apps.catalog.views.ProductTypeDetailView | dynamic or none
api/v1/units/<int:unit_id>/ | ['GET', 'PATCH'] | apps.catalog.views.UnitOfMeasureDetailView | dynamic or none
api/v1/units/<int:unit_id>/activate/ | ['POST'] | apps.catalog.views.UnitOfMeasureActivateView | dynamic or none
api/v1/units/<int:unit_id>/deactivate/ | ['POST'] | apps.catalog.views.UnitOfMeasureDeactivateView | dynamic or none
api/v1/material-categories/ | ['GET', 'POST'] | apps.catalog.views.MaterialCategoryListCreateView | dynamic or none
api/v1/material-categories/<int:category_id>/ | ['GET', 'PATCH'] | apps.catalog.views.MaterialCategoryDetailView | dynamic or none
api/v1/material-categories/<int:category_id>/activate/ | ['POST'] | apps.catalog.views.MaterialCategoryActivateView | dynamic or none
api/v1/material-categories/<int:category_id>/deactivate/ | ['POST'] | apps.catalog.views.MaterialCategoryDeactivateView | dynamic or none
api/v1/materials/ | ['GET', 'POST'] | apps.catalog.views.MaterialListCreateView | dynamic or none
api/v1/materials/suppliers/ | ['GET'] | apps.catalog.views.MaterialSupplierOptionsView | dynamic or none
api/v1/materials/<int:material_id>/ | ['GET', 'PATCH'] | apps.catalog.views.MaterialDetailView | dynamic or none
api/v1/materials/<int:material_id>/activate/ | ['POST'] | apps.catalog.views.MaterialActivateView | dynamic or none
api/v1/materials/<int:material_id>/deactivate/ | ['POST'] | apps.catalog.views.MaterialDeactivateView | dynamic or none
api/v1/container-types/ | ['GET', 'POST'] | apps.receiving.views.ContainerTypeListCreateView | dynamic or none
api/v1/container-types/<int:container_type_id>/ | ['GET', 'PATCH'] | apps.receiving.views.ContainerTypeDetailView | dynamic or none
api/v1/container-types/<int:container_type_id>/activate/ | ['POST'] | apps.receiving.views.ContainerTypeActivateView | dynamic or none
api/v1/container-types/<int:container_type_id>/deactivate/ | ['POST'] | apps.receiving.views.ContainerTypeDeactivateView | dynamic or none
api/v1/materials/import-preview/ | ['POST'] | apps.material_imports.views.MaterialImportPreviewView | dynamic or none
api/v1/materials/import-preview/<int:batch_id>/ | ['GET'] | apps.material_imports.views.MaterialImportPreviewDetailView | dynamic or none
api/v1/materials/import-commit/ | ['POST'] | apps.material_imports.views.MaterialImportCommitView | dynamic or none
api/v1/material-specifications/ | ['GET', 'POST'] | apps.quality.views.MaterialSpecificationListCreateView | dynamic or none
api/v1/material-specifications/<int:specification_id>/ | ['GET', 'PATCH'] | apps.quality.views.MaterialSpecificationDetailView | dynamic or none
api/v1/material-specifications/<int:specification_id>/versions/ | ['GET', 'POST'] | apps.quality.views.SpecificationVersionListCreateView | dynamic or none
api/v1/material-specifications/<int:specification_id>/versions/<int:version_id>/ | ['GET', 'PATCH'] | apps.quality.views.SpecificationVersionDetailView | dynamic or none
api/v1/auth/csrf/ | ['GET'] | apps.authentication.views.CsrfBootstrapView | dynamic or none
api/v1/auth/login/ | ['POST'] | apps.authentication.views.LoginView | dynamic or none
api/v1/auth/refresh/ | ['POST'] | apps.authentication.views.RefreshView | dynamic or none
api/v1/auth/logout/ | ['POST'] | apps.authentication.views.LogoutView | dynamic or none
api/v1/auth/me/ | ['GET'] | apps.authentication.views.MeView | dynamic or none
api/v1/companies/<int:company_id>/batch-plans/planning-units/ | ['GET'] | apps.batch_plans.views.BatchPlanningUnitsView | dynamic or none
api/v1/companies/<int:company_id>/batch-plans/eligible-revisions/ | ['GET'] | apps.batch_plans.views.BatchPlanningEligibleRevisionsView | dynamic or none
api/v1/companies/<int:company_id>/batch-plans/ | ['GET', 'POST'] | apps.batch_plans.views.BatchPlanListCreateView | dynamic or none
api/v1/companies/<int:company_id>/batch-plans/<int:plan_id>/ | ['GET', 'PATCH'] | apps.batch_plans.views.BatchPlanDetailView | dynamic or none
api/v1/companies/<int:company_id>/batch-plans/<int:plan_id>/requirement-preview/ | ['GET'] | apps.batch_plans.views.BatchPlanRequirementPreviewView | dynamic or none
api/v1/companies/<int:company_id>/batch-plans/<int:plan_id>/allocate-number/ | ['POST'] | apps.batch_plans.views.BatchPlanAllocateNumberView | dynamic or none
api/v1/companies/<int:company_id>/batch-register/ | ['GET'] | apps.batch_register.views.BatchRegisterListView | dynamic or none
api/v1/companies/<int:company_id>/invoice-history/ | ['GET'] | apps.bmr.views.InvoiceHistoryView | dynamic or none
api/v1/companies/<int:company_id>/invoice-history/<int:document_id>/ | ['GET'] | apps.bmr.views.InvoiceHistoryView | dynamic or none
api/v1/companies/<int:company_id>/batch-plans/<int:plan_id>/bmr/ | ['GET', 'POST'] | apps.bmr.views.BMRForPlanView | dynamic or none
api/v1/companies/<int:company_id>/bmr/<int:bmr_id>/lines/<int:line_id>/ | ['PATCH'] | apps.bmr.views.BMRLineDetailView | dynamic or none
api/v1/companies/<int:company_id>/bmr-documents/ | ['GET', 'POST'] | apps.bmr.views.BMRDocumentListCreateView | dynamic or none
api/v1/companies/<int:company_id>/bmr-documents/<str:order_id>/ | ['GET'] | apps.bmr.views.BMRDocumentDetailView | dynamic or none
api/v1/companies/bmr-documents/ | ['GET', 'POST'] | apps.bmr.views.BMRDocumentListCreateView | dynamic or none
api/v1/companies/bmr-documents/<str:order_id>/ | ['GET'] | apps.bmr.views.BMRDocumentDetailView | dynamic or none
api/v1/companies/<int:company_id>/production-statuses/ | ['GET', 'POST'] | apps.bmr.views.ProductionOrderStatusListCreateView | dynamic or none
api/v1/companies/<int:company_id>/production-statuses/<str:order_id>/ | ['GET', 'PATCH'] | apps.bmr.views.ProductionOrderStatusDetailView | dynamic or none
api/v1/companies/<int:company_id>/production-statuses/<str:order_id>/qa-release/ | ['POST'] | apps.bmr.views.ProductionOrderQaReleaseView | dynamic or none
api/v1/companies/production-statuses/ | ['GET', 'POST'] | apps.bmr.views.ProductionOrderStatusListCreateView | dynamic or none
api/v1/companies/production-statuses/<str:order_id>/ | ['GET', 'PATCH'] | apps.bmr.views.ProductionOrderStatusDetailView | dynamic or none
api/v1/companies/<int:company_id>/orders/<str:order_id>/send-to-records/ | ['POST'] | apps.bmr.views.OrderSendToRecordsActionView | dynamic or none
api/v1/companies/orders/<str:order_id>/send-to-records/ | ['POST'] | apps.bmr.views.OrderSendToRecordsActionView | dynamic or none
api/v1/companies/<int:company_id>/orders/<str:order_id>/dispatch-confirm/ | ['POST'] | apps.bmr.views.OrderDispatchConfirmActionView | dynamic or none
api/v1/companies/orders/<str:order_id>/dispatch-confirm/ | ['POST'] | apps.bmr.views.OrderDispatchConfirmActionView | dynamic or none
api/v1/companies/<int:company_id>/orders/<str:order_id>/dispatch/ | ['POST'] | apps.bmr.views.OrderDispatchActionView | dynamic or none
api/v1/companies/orders/<str:order_id>/dispatch/ | ['POST'] | apps.bmr.views.OrderDispatchActionView | dynamic or none
api/v1/companies/<int:company_id>/orders/<str:order_id>/return-to-production/ | ['POST'] | apps.bmr.views.OrderReturnToProductionActionView | dynamic or none
api/v1/companies/orders/<str:order_id>/return-to-production/ | ['POST'] | apps.bmr.views.OrderReturnToProductionActionView | dynamic or none
api/v1/companies/<int:company_id>/orders/<str:order_id>/back-to-coa/ | ['POST'] | apps.bmr.views.OrderBackToCoaActionView | dynamic or none
api/v1/companies/orders/<str:order_id>/back-to-coa/ | ['POST'] | apps.bmr.views.OrderBackToCoaActionView | dynamic or none
api/v1/companies/<int:company_id>/records/ | ['GET'] | apps.bmr.views.RecordsOrderListView | dynamic or none
api/v1/companies/records/ | ['GET'] | apps.bmr.views.RecordsOrderListView | dynamic or none
api/v1/companies/<int:company_id>/dispatch/tracking/ | ['GET'] | apps.bmr.views.DispatchTrackingListView | dynamic or none
api/v1/companies/dispatch/tracking/ | ['GET'] | apps.bmr.views.DispatchTrackingListView | dynamic or none
api/v1/companies/<int:company_id>/dispatch/records/ | ['GET'] | apps.bmr.views.DispatchRecordListView | dynamic or none
api/v1/companies/dispatch/records/ | ['GET'] | apps.bmr.views.DispatchRecordListView | dynamic or none
api/v1/companies/<int:company_id>/dispatch/ | ['GET'] | apps.bmr.views.RecordsOrderListView | dynamic or none
api/v1/companies/dispatch/ | ['GET'] | apps.bmr.views.RecordsOrderListView | dynamic or none
api/v1/companies/<int:company_id>/orders/<str:order_id>/documents/<str:doc_type>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | apps.bmr.views.OrderDocumentDetailView | dynamic or none
api/v1/companies/orders/<str:order_id>/documents/<str:doc_type>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | apps.bmr.views.OrderDocumentDetailView | dynamic or none
api/v1/companies/<int:company_id>/orders/<str:order_id>/documents/ | ['POST'] | apps.bmr.views.OrderDocumentSaveView | dynamic or none
api/v1/companies/orders/<str:order_id>/documents/ | ['POST'] | apps.bmr.views.OrderDocumentSaveView | dynamic or none
api/v1/companies/<int:company_id>/orders/<str:order_id>/upload/ | ['POST'] | apps.bmr.views.OrderDocumentUploadView | dynamic or none
api/v1/bmr/<int:company_id>/invoice-history/ | ['GET'] | apps.bmr.views.InvoiceHistoryView | dynamic or none
api/v1/bmr/<int:company_id>/invoice-history/<int:document_id>/ | ['GET'] | apps.bmr.views.InvoiceHistoryView | dynamic or none
api/v1/bmr/<int:company_id>/batch-plans/<int:plan_id>/bmr/ | ['GET', 'POST'] | apps.bmr.views.BMRForPlanView | dynamic or none
api/v1/bmr/<int:company_id>/bmr/<int:bmr_id>/lines/<int:line_id>/ | ['PATCH'] | apps.bmr.views.BMRLineDetailView | dynamic or none
api/v1/bmr/<int:company_id>/bmr-documents/ | ['GET', 'POST'] | apps.bmr.views.BMRDocumentListCreateView | dynamic or none
api/v1/bmr/<int:company_id>/bmr-documents/<str:order_id>/ | ['GET'] | apps.bmr.views.BMRDocumentDetailView | dynamic or none
api/v1/bmr/bmr-documents/ | ['GET', 'POST'] | apps.bmr.views.BMRDocumentListCreateView | dynamic or none
api/v1/bmr/bmr-documents/<str:order_id>/ | ['GET'] | apps.bmr.views.BMRDocumentDetailView | dynamic or none
api/v1/bmr/<int:company_id>/production-statuses/ | ['GET', 'POST'] | apps.bmr.views.ProductionOrderStatusListCreateView | dynamic or none
api/v1/bmr/<int:company_id>/production-statuses/<str:order_id>/ | ['GET', 'PATCH'] | apps.bmr.views.ProductionOrderStatusDetailView | dynamic or none
api/v1/bmr/<int:company_id>/production-statuses/<str:order_id>/qa-release/ | ['POST'] | apps.bmr.views.ProductionOrderQaReleaseView | dynamic or none
api/v1/bmr/production-statuses/ | ['GET', 'POST'] | apps.bmr.views.ProductionOrderStatusListCreateView | dynamic or none
api/v1/bmr/production-statuses/<str:order_id>/ | ['GET', 'PATCH'] | apps.bmr.views.ProductionOrderStatusDetailView | dynamic or none
api/v1/bmr/<int:company_id>/orders/<str:order_id>/send-to-records/ | ['POST'] | apps.bmr.views.OrderSendToRecordsActionView | dynamic or none
api/v1/bmr/orders/<str:order_id>/send-to-records/ | ['POST'] | apps.bmr.views.OrderSendToRecordsActionView | dynamic or none
api/v1/bmr/<int:company_id>/orders/<str:order_id>/dispatch-confirm/ | ['POST'] | apps.bmr.views.OrderDispatchConfirmActionView | dynamic or none
api/v1/bmr/orders/<str:order_id>/dispatch-confirm/ | ['POST'] | apps.bmr.views.OrderDispatchConfirmActionView | dynamic or none
api/v1/bmr/<int:company_id>/orders/<str:order_id>/dispatch/ | ['POST'] | apps.bmr.views.OrderDispatchActionView | dynamic or none
api/v1/bmr/orders/<str:order_id>/dispatch/ | ['POST'] | apps.bmr.views.OrderDispatchActionView | dynamic or none
api/v1/bmr/<int:company_id>/orders/<str:order_id>/return-to-production/ | ['POST'] | apps.bmr.views.OrderReturnToProductionActionView | dynamic or none
api/v1/bmr/orders/<str:order_id>/return-to-production/ | ['POST'] | apps.bmr.views.OrderReturnToProductionActionView | dynamic or none
api/v1/bmr/<int:company_id>/orders/<str:order_id>/back-to-coa/ | ['POST'] | apps.bmr.views.OrderBackToCoaActionView | dynamic or none
api/v1/bmr/orders/<str:order_id>/back-to-coa/ | ['POST'] | apps.bmr.views.OrderBackToCoaActionView | dynamic or none
api/v1/bmr/<int:company_id>/records/ | ['GET'] | apps.bmr.views.RecordsOrderListView | dynamic or none
api/v1/bmr/records/ | ['GET'] | apps.bmr.views.RecordsOrderListView | dynamic or none
api/v1/bmr/<int:company_id>/dispatch/tracking/ | ['GET'] | apps.bmr.views.DispatchTrackingListView | dynamic or none
api/v1/bmr/dispatch/tracking/ | ['GET'] | apps.bmr.views.DispatchTrackingListView | dynamic or none
api/v1/bmr/<int:company_id>/dispatch/records/ | ['GET'] | apps.bmr.views.DispatchRecordListView | dynamic or none
api/v1/bmr/dispatch/records/ | ['GET'] | apps.bmr.views.DispatchRecordListView | dynamic or none
api/v1/bmr/<int:company_id>/dispatch/ | ['GET'] | apps.bmr.views.RecordsOrderListView | dynamic or none
api/v1/bmr/dispatch/ | ['GET'] | apps.bmr.views.RecordsOrderListView | dynamic or none
api/v1/bmr/<int:company_id>/orders/<str:order_id>/documents/<str:doc_type>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | apps.bmr.views.OrderDocumentDetailView | dynamic or none
api/v1/bmr/orders/<str:order_id>/documents/<str:doc_type>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | apps.bmr.views.OrderDocumentDetailView | dynamic or none
api/v1/bmr/<int:company_id>/orders/<str:order_id>/documents/ | ['POST'] | apps.bmr.views.OrderDocumentSaveView | dynamic or none
api/v1/bmr/orders/<str:order_id>/documents/ | ['POST'] | apps.bmr.views.OrderDocumentSaveView | dynamic or none
api/v1/bmr/<int:company_id>/orders/<str:order_id>/upload/ | ['POST'] | apps.bmr.views.OrderDocumentUploadView | dynamic or none
api/v1/<int:company_id>/invoice-history/ | ['GET'] | apps.bmr.views.InvoiceHistoryView | dynamic or none
api/v1/<int:company_id>/invoice-history/<int:document_id>/ | ['GET'] | apps.bmr.views.InvoiceHistoryView | dynamic or none
api/v1/<int:company_id>/batch-plans/<int:plan_id>/bmr/ | ['GET', 'POST'] | apps.bmr.views.BMRForPlanView | dynamic or none
api/v1/<int:company_id>/bmr/<int:bmr_id>/lines/<int:line_id>/ | ['PATCH'] | apps.bmr.views.BMRLineDetailView | dynamic or none
api/v1/<int:company_id>/bmr-documents/ | ['GET', 'POST'] | apps.bmr.views.BMRDocumentListCreateView | dynamic or none
api/v1/<int:company_id>/bmr-documents/<str:order_id>/ | ['GET'] | apps.bmr.views.BMRDocumentDetailView | dynamic or none
api/v1/bmr-documents/ | ['GET', 'POST'] | apps.bmr.views.BMRDocumentListCreateView | dynamic or none
api/v1/bmr-documents/<str:order_id>/ | ['GET'] | apps.bmr.views.BMRDocumentDetailView | dynamic or none
api/v1/<int:company_id>/production-statuses/ | ['GET', 'POST'] | apps.bmr.views.ProductionOrderStatusListCreateView | dynamic or none
api/v1/<int:company_id>/production-statuses/<str:order_id>/ | ['GET', 'PATCH'] | apps.bmr.views.ProductionOrderStatusDetailView | dynamic or none
api/v1/<int:company_id>/production-statuses/<str:order_id>/qa-release/ | ['POST'] | apps.bmr.views.ProductionOrderQaReleaseView | dynamic or none
api/v1/production-statuses/ | ['GET', 'POST'] | apps.bmr.views.ProductionOrderStatusListCreateView | dynamic or none
api/v1/production-statuses/<str:order_id>/ | ['GET', 'PATCH'] | apps.bmr.views.ProductionOrderStatusDetailView | dynamic or none
api/v1/<int:company_id>/orders/<str:order_id>/send-to-records/ | ['POST'] | apps.bmr.views.OrderSendToRecordsActionView | dynamic or none
api/v1/orders/<str:order_id>/send-to-records/ | ['POST'] | apps.bmr.views.OrderSendToRecordsActionView | dynamic or none
api/v1/<int:company_id>/orders/<str:order_id>/dispatch-confirm/ | ['POST'] | apps.bmr.views.OrderDispatchConfirmActionView | dynamic or none
api/v1/orders/<str:order_id>/dispatch-confirm/ | ['POST'] | apps.bmr.views.OrderDispatchConfirmActionView | dynamic or none
api/v1/<int:company_id>/orders/<str:order_id>/dispatch/ | ['POST'] | apps.bmr.views.OrderDispatchActionView | dynamic or none
api/v1/orders/<str:order_id>/dispatch/ | ['POST'] | apps.bmr.views.OrderDispatchActionView | dynamic or none
api/v1/<int:company_id>/orders/<str:order_id>/return-to-production/ | ['POST'] | apps.bmr.views.OrderReturnToProductionActionView | dynamic or none
api/v1/orders/<str:order_id>/return-to-production/ | ['POST'] | apps.bmr.views.OrderReturnToProductionActionView | dynamic or none
api/v1/<int:company_id>/orders/<str:order_id>/back-to-coa/ | ['POST'] | apps.bmr.views.OrderBackToCoaActionView | dynamic or none
api/v1/orders/<str:order_id>/back-to-coa/ | ['POST'] | apps.bmr.views.OrderBackToCoaActionView | dynamic or none
api/v1/<int:company_id>/records/ | ['GET'] | apps.bmr.views.RecordsOrderListView | dynamic or none
api/v1/records/ | ['GET'] | apps.bmr.views.RecordsOrderListView | dynamic or none
api/v1/<int:company_id>/dispatch/tracking/ | ['GET'] | apps.bmr.views.DispatchTrackingListView | dynamic or none
api/v1/dispatch/tracking/ | ['GET'] | apps.bmr.views.DispatchTrackingListView | dynamic or none
api/v1/<int:company_id>/dispatch/records/ | ['GET'] | apps.bmr.views.DispatchRecordListView | dynamic or none
api/v1/dispatch/records/ | ['GET'] | apps.bmr.views.DispatchRecordListView | dynamic or none
api/v1/<int:company_id>/dispatch/ | ['GET'] | apps.bmr.views.RecordsOrderListView | dynamic or none
api/v1/dispatch/ | ['GET'] | apps.bmr.views.RecordsOrderListView | dynamic or none
api/v1/<int:company_id>/orders/<str:order_id>/documents/<str:doc_type>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | apps.bmr.views.OrderDocumentDetailView | dynamic or none
api/v1/orders/<str:order_id>/documents/<str:doc_type>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | apps.bmr.views.OrderDocumentDetailView | dynamic or none
api/v1/<int:company_id>/orders/<str:order_id>/documents/ | ['POST'] | apps.bmr.views.OrderDocumentSaveView | dynamic or none
api/v1/orders/<str:order_id>/documents/ | ['POST'] | apps.bmr.views.OrderDocumentSaveView | dynamic or none
api/v1/<int:company_id>/orders/<str:order_id>/upload/ | ['POST'] | apps.bmr.views.OrderDocumentUploadView | dynamic or none
api/<int:company_id>/invoice-history/ | ['GET'] | apps.bmr.views.InvoiceHistoryView | dynamic or none
api/<int:company_id>/invoice-history/<int:document_id>/ | ['GET'] | apps.bmr.views.InvoiceHistoryView | dynamic or none
api/<int:company_id>/batch-plans/<int:plan_id>/bmr/ | ['GET', 'POST'] | apps.bmr.views.BMRForPlanView | dynamic or none
api/<int:company_id>/bmr/<int:bmr_id>/lines/<int:line_id>/ | ['PATCH'] | apps.bmr.views.BMRLineDetailView | dynamic or none
api/<int:company_id>/bmr-documents/ | ['GET', 'POST'] | apps.bmr.views.BMRDocumentListCreateView | dynamic or none
api/<int:company_id>/bmr-documents/<str:order_id>/ | ['GET'] | apps.bmr.views.BMRDocumentDetailView | dynamic or none
api/bmr-documents/ | ['GET', 'POST'] | apps.bmr.views.BMRDocumentListCreateView | dynamic or none
api/bmr-documents/<str:order_id>/ | ['GET'] | apps.bmr.views.BMRDocumentDetailView | dynamic or none
api/<int:company_id>/production-statuses/ | ['GET', 'POST'] | apps.bmr.views.ProductionOrderStatusListCreateView | dynamic or none
api/<int:company_id>/production-statuses/<str:order_id>/ | ['GET', 'PATCH'] | apps.bmr.views.ProductionOrderStatusDetailView | dynamic or none
api/<int:company_id>/production-statuses/<str:order_id>/qa-release/ | ['POST'] | apps.bmr.views.ProductionOrderQaReleaseView | dynamic or none
api/production-statuses/ | ['GET', 'POST'] | apps.bmr.views.ProductionOrderStatusListCreateView | dynamic or none
api/production-statuses/<str:order_id>/ | ['GET', 'PATCH'] | apps.bmr.views.ProductionOrderStatusDetailView | dynamic or none
api/<int:company_id>/orders/<str:order_id>/send-to-records/ | ['POST'] | apps.bmr.views.OrderSendToRecordsActionView | dynamic or none
api/orders/<str:order_id>/send-to-records/ | ['POST'] | apps.bmr.views.OrderSendToRecordsActionView | dynamic or none
api/<int:company_id>/orders/<str:order_id>/dispatch-confirm/ | ['POST'] | apps.bmr.views.OrderDispatchConfirmActionView | dynamic or none
api/orders/<str:order_id>/dispatch-confirm/ | ['POST'] | apps.bmr.views.OrderDispatchConfirmActionView | dynamic or none
api/<int:company_id>/orders/<str:order_id>/dispatch/ | ['POST'] | apps.bmr.views.OrderDispatchActionView | dynamic or none
api/orders/<str:order_id>/dispatch/ | ['POST'] | apps.bmr.views.OrderDispatchActionView | dynamic or none
api/<int:company_id>/orders/<str:order_id>/return-to-production/ | ['POST'] | apps.bmr.views.OrderReturnToProductionActionView | dynamic or none
api/orders/<str:order_id>/return-to-production/ | ['POST'] | apps.bmr.views.OrderReturnToProductionActionView | dynamic or none
api/<int:company_id>/orders/<str:order_id>/back-to-coa/ | ['POST'] | apps.bmr.views.OrderBackToCoaActionView | dynamic or none
api/orders/<str:order_id>/back-to-coa/ | ['POST'] | apps.bmr.views.OrderBackToCoaActionView | dynamic or none
api/<int:company_id>/records/ | ['GET'] | apps.bmr.views.RecordsOrderListView | dynamic or none
api/records/ | ['GET'] | apps.bmr.views.RecordsOrderListView | dynamic or none
api/<int:company_id>/dispatch/tracking/ | ['GET'] | apps.bmr.views.DispatchTrackingListView | dynamic or none
api/dispatch/tracking/ | ['GET'] | apps.bmr.views.DispatchTrackingListView | dynamic or none
api/<int:company_id>/dispatch/records/ | ['GET'] | apps.bmr.views.DispatchRecordListView | dynamic or none
api/dispatch/records/ | ['GET'] | apps.bmr.views.DispatchRecordListView | dynamic or none
api/<int:company_id>/dispatch/ | ['GET'] | apps.bmr.views.RecordsOrderListView | dynamic or none
api/dispatch/ | ['GET'] | apps.bmr.views.RecordsOrderListView | dynamic or none
api/<int:company_id>/orders/<str:order_id>/documents/<str:doc_type>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | apps.bmr.views.OrderDocumentDetailView | dynamic or none
api/orders/<str:order_id>/documents/<str:doc_type>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | apps.bmr.views.OrderDocumentDetailView | dynamic or none
api/<int:company_id>/orders/<str:order_id>/documents/ | ['POST'] | apps.bmr.views.OrderDocumentSaveView | dynamic or none
api/orders/<str:order_id>/documents/ | ['POST'] | apps.bmr.views.OrderDocumentSaveView | dynamic or none
api/<int:company_id>/orders/<str:order_id>/upload/ | ['POST'] | apps.bmr.views.OrderDocumentUploadView | dynamic or none
api/v1/companies/ | ['GET', 'POST'] | apps.companies.views.CompanyListCreateView | dynamic or none
api/v1/companies/mine/ | ['GET'] | apps.companies.views.MyCompaniesView | dynamic or none
api/v1/companies/<int:company_id>/ | ['GET', 'PATCH'] | apps.companies.views.CompanyDetailView | dynamic or none
api/v1/companies/<int:company_id>/activate/ | ['POST'] | apps.companies.views.CompanyActivateView | dynamic or none
api/v1/companies/<int:company_id>/deactivate/ | ['POST'] | apps.companies.views.CompanyDeactivateView | dynamic or none
api/v1/companies/<int:company_id>/my-permissions/ | ['GET'] | apps.permissions.views.MyCompanyPermissionsView | dynamic or none
api/v1/companies/<int:company_id>/roles/ | ['GET', 'POST'] | apps.permissions.views.CompanyRoleListCreateView | dynamic or none
api/v1/companies/<int:company_id>/roles/<int:role_id>/ | ['GET', 'PATCH'] | apps.permissions.views.CompanyRoleDetailView | dynamic or none
api/v1/companies/<int:company_id>/roles/<int:role_id>/activate/ | ['POST'] | apps.permissions.views.CompanyRoleActivateView | dynamic or none
api/v1/companies/<int:company_id>/roles/<int:role_id>/deactivate/ | ['POST'] | apps.permissions.views.CompanyRoleDeactivateView | dynamic or none
api/v1/companies/<int:company_id>/roles/<int:role_id>/permissions/ | ['PUT'] | apps.permissions.views.RolePermissionsView | dynamic or none
api/v1/companies/<int:company_id>/customers/import-preview/ | ['POST'] | apps.customers.views.CustomerImportPreviewView | dynamic or none
api/v1/companies/<int:company_id>/customers/import-commit/ | ['POST'] | apps.customers.views.CustomerImportCommitView | dynamic or none
api/v1/companies/<int:company_id>/customers/ | ['GET', 'POST'] | apps.customers.views.CustomerListCreateView | dynamic or none
api/v1/companies/<int:company_id>/customers/<int:customer_id>/ | ['GET', 'PATCH', 'DELETE'] | apps.customers.views.CustomerDetailView | dynamic or none
api/v1/companies/<int:company_id>/customers/<int:customer_id>/activate/ | ['POST'] | apps.customers.views.CustomerActivateView | dynamic or none
api/v1/companies/<int:company_id>/customers/<int:customer_id>/deactivate/ | ['POST'] | apps.customers.views.CustomerDeactivateView | dynamic or none
api/v1/companies/<int:company_id>/formulas/import-preview/ | ['POST'] | apps.formula_imports.views.FormulaImportPreviewView | dynamic or none
api/v1/companies/<int:company_id>/formulas/import-preview/<int:batch_id>/ | ['GET'] | apps.formula_imports.views.FormulaImportPreviewDetailView | dynamic or none
api/v1/companies/<int:company_id>/formulas/import-commit/ | ['POST'] | apps.formula_imports.views.FormulaImportCommitView | dynamic or none
api/v1/companies/<int:company_id>/formula-approval-policy/ | ['GET', 'PATCH'] | apps.formulas.views.ApprovalPolicyView | dynamic or none
api/v1/companies/<int:company_id>/formulas/<int:formula_id>/revisions/<int:revision_id>/submit/ | ['POST'] | apps.formulas.views.RevisionSubmitView | dynamic or none
api/v1/companies/<int:company_id>/formulas/<int:formula_id>/revisions/<int:revision_id>/reject/ | ['POST'] | apps.formulas.views.RevisionRejectView | dynamic or none
api/v1/companies/<int:company_id>/formulas/<int:formula_id>/revisions/<int:revision_id>/approve/ | ['POST'] | apps.formulas.views.RevisionApproveView | dynamic or none
api/v1/companies/<int:company_id>/formulas/<int:formula_id>/revisions/<int:revision_id>/approval-preview/ | ['GET'] | apps.formulas.views.RevisionApprovalPreviewView | dynamic or none
api/v1/companies/<int:company_id>/formulas/ | ['GET', 'POST'] | apps.formulas.views.FormulaListCreateView | dynamic or none
api/v1/companies/<int:company_id>/formulas/<int:formula_id>/ | ['GET', 'PATCH'] | apps.formulas.views.FormulaDetailView | dynamic or none
api/v1/companies/<int:company_id>/formulas/<int:formula_id>/revisions/ | ['GET', 'POST'] | apps.formulas.views.RevisionListCreateView | dynamic or none
api/v1/companies/<int:company_id>/formulas/<int:formula_id>/revisions/<int:revision_id>/ | ['GET', 'PATCH'] | apps.formulas.views.RevisionDetailView | dynamic or none
api/v1/companies/<int:company_id>/formulas/<int:formula_id>/revisions/<int:revision_id>/requirement-preview/ | ['GET'] | apps.formulas.views.RevisionRequirementPreviewView | dynamic or none
api/v1/companies/<int:company_id>/formula-slips/ | ['GET', 'POST'] | apps.formulas.views.ProductFormulaSlipView | dynamic or none
api/v1/companies/<int:company_id>/products/import-preview/ | ['POST'] | apps.product_imports.views.ProductImportPreviewView | dynamic or none
api/v1/companies/<int:company_id>/products/import-preview/<int:batch_id>/ | ['GET'] | apps.product_imports.views.ProductImportPreviewDetailView | dynamic or none
api/v1/companies/<int:company_id>/products/import-commit/ | ['POST'] | apps.product_imports.views.ProductImportCommitView | dynamic or none
api/v1/companies/<int:company_id>/products/ | ['GET', 'POST'] | apps.products.views.ProductListCreateView | dynamic or none
api/v1/companies/<int:company_id>/products/<int:product_id>/ | ['GET', 'PATCH', 'DELETE'] | apps.products.views.ProductDetailView | dynamic or none
api/v1/companies/<int:company_id>/products/<int:product_id>/activate/ | ['POST'] | apps.products.views.ProductActivateView | dynamic or none
api/v1/companies/<int:company_id>/products/<int:product_id>/deactivate/ | ['POST'] | apps.products.views.ProductDeactivateView | dynamic or none
api/v1/companies/<int:company_id>/purchase-requests/ | ['GET', 'POST'] | apps.purchasing.views.PurchaseRequestListCreateView | dynamic or none
api/v1/companies/<int:company_id>/purchase-requests/<int:request_id>/ | ['GET', 'PATCH'] | apps.purchasing.views.PurchaseRequestDetailView | dynamic or none
api/v1/companies/<int:company_id>/purchase-requests/<int:request_id>/submit/ | ['POST'] | apps.purchasing.views.PurchaseRequestSubmitView | dynamic or none
api/v1/companies/<int:company_id>/purchase-requests/<int:request_id>/cancel/ | ['POST'] | apps.purchasing.views.PurchaseRequestCancelView | dynamic or none
api/v1/companies/<int:company_id>/purchase-requests/<int:request_id>/approve/ | ['POST'] | apps.purchasing.views.PurchaseRequestApproveView | dynamic or none
api/v1/companies/<int:company_id>/purchase-requests/<int:request_id>/reject/ | ['POST'] | apps.purchasing.views.PurchaseRequestRejectView | dynamic or none
api/v1/companies/<int:company_id>/purchase-requests/<int:request_id>/revise/ | ['POST'] | apps.purchasing.views.PurchaseRequestReviseView | dynamic or none
api/v1/companies/<int:company_id>/purchase-orders/ | ['GET', 'POST'] | apps.purchasing.views.PurchaseOrderListCreateView | dynamic or none
api/v1/companies/<int:company_id>/purchase-orders/<int:order_id>/ | ['GET', 'PATCH'] | apps.purchasing.views.PurchaseOrderDetailView | dynamic or none
api/v1/companies/<int:company_id>/purchase-orders/<int:order_id>/cancel/ | ['POST'] | apps.purchasing.views.PurchaseOrderCancelView | dynamic or none
api/v1/companies/<int:company_id>/purchase-orders/<int:order_id>/issue/ | ['POST'] | apps.purchasing.views.PurchaseOrderIssueView | dynamic or none
api/v1/companies/<int:company_id>/suppliers/ | ['GET'] | apps.purchasing.views.PurchasingSupplierListView | dynamic or none
api/v1/companies/<int:company_id>/quotations/ | ['GET', 'POST'] | apps.quotations.views.QuotationListCreateView | dynamic or none
api/v1/companies/<int:company_id>/quotations/<int:quotation_id>/ | ['GET', 'PATCH'] | apps.quotations.views.QuotationDetailView | dynamic or none
api/v1/companies/<int:company_id>/sales-orders/ | ['GET', 'POST'] | apps.sales_orders.views.SalesOrderListCreateView | dynamic or none
api/v1/companies/<int:company_id>/sales-orders/<int:sales_order_id>/ | ['GET', 'PATCH', 'DELETE'] | apps.sales_orders.views.SalesOrderDetailView | dynamic or none
api/v1/companies/<int:company_id>/sales-orders/<int:sales_order_id>/workflow-stage/ | ['PATCH'] | apps.sales_orders.views.SalesOrderWorkflowStageView | dynamic or none
api/v1/companies/<int:company_id>/sales-orders/<int:sales_order_id>/confirmation-preview/ | ['GET'] | apps.sales_orders.views.SalesOrderConfirmationPreviewView | dynamic or none
api/v1/companies/<int:company_id>/sales-orders/<int:sales_order_id>/confirm/ | ['POST'] | apps.sales_orders.views.SalesOrderConfirmView | dynamic or none
api/v1/companies/<int:company_id>/sales-order-confirmation-policy/ | ['GET', 'PATCH'] | apps.sales_orders.views.ConfirmationPolicyView | dynamic or none
api/v1/companies/<int:company_id>/hrms/dashboard/summary/ | ['GET'] | apps.hrms.views.DashboardSummaryView | dynamic or none
api/v1/companies/<int:company_id>/hrms/employees/ | ['GET', 'POST'] | apps.hrms.views.EmployeeListCreateView | dynamic or none
api/v1/companies/<int:company_id>/hrms/employees/<int:user_id>/ | ['GET', 'PATCH', 'DELETE'] | apps.hrms.views.EmployeeDetailView | dynamic or none
api/v1/companies/<int:company_id>/hrms/employees/<int:user_id>/activate/ | ['POST'] | apps.hrms.views.EmployeeActivateView | dynamic or none
api/v1/companies/<int:company_id>/hrms/employees/<int:user_id>/deactivate/ | ['POST'] | apps.hrms.views.EmployeeDeactivateView | dynamic or none
api/v1/companies/<int:company_id>/hrms/departments/ | ['GET', 'POST'] | apps.hrms.views.DepartmentListCreateView | DepartmentSerializer
api/v1/companies/<int:company_id>/hrms/departments/<int:pk>/ | ['GET', 'PUT', 'PATCH', 'DELETE'] | apps.hrms.views.DepartmentDetailView | DepartmentSerializer
api/v1/companies/<int:company_id>/hrms/designations/ | ['GET', 'POST'] | apps.hrms.views.DesignationListCreateView | DesignationSerializer
api/v1/companies/<int:company_id>/hrms/designations/<int:pk>/ | ['GET', 'PUT', 'PATCH', 'DELETE'] | apps.hrms.views.DesignationDetailView | DesignationSerializer
api/v1/companies/<int:company_id>/hrms/shifts/ | ['GET', 'POST'] | apps.hrms.views.ShiftListCreateView | ShiftSerializer
api/v1/companies/<int:company_id>/hrms/shifts/<int:pk>/ | ['GET', 'PUT', 'PATCH', 'DELETE'] | apps.hrms.views.ShiftDetailView | ShiftSerializer
api/v1/companies/<int:company_id>/hrms/holidays/ | ['GET', 'POST'] | apps.hrms.views.HolidayListCreateView | HolidaySerializer
api/v1/companies/<int:company_id>/hrms/holidays/<int:pk>/ | ['GET', 'PUT', 'PATCH', 'DELETE'] | apps.hrms.views.HolidayDetailView | HolidaySerializer
api/v1/companies/<int:company_id>/hrms/leave-types/ | ['GET', 'POST'] | apps.hrms.views.LeaveTypeListCreateView | LeaveTypeSerializer
api/v1/companies/<int:company_id>/hrms/leave-types/<int:pk>/ | ['GET', 'PUT', 'PATCH', 'DELETE'] | apps.hrms.views.LeaveTypeDetailView | LeaveTypeSerializer
api/v1/companies/<int:company_id>/hrms/attendance/ | ['GET', 'POST'] | apps.hrms.views.AttendanceListCreateView | AttendanceRecordSerializer
api/v1/companies/<int:company_id>/hrms/attendance/<int:pk>/ | ['GET', 'PUT', 'PATCH', 'DELETE'] | apps.hrms.views.AttendanceDetailView | AttendanceRecordSerializer
api/v1/companies/<int:company_id>/hrms/attendance/check-in/ | ['POST'] | apps.hrms.views.AttendanceCheckInView | dynamic or none
api/v1/companies/<int:company_id>/hrms/attendance/check-out/ | ['POST'] | apps.hrms.views.AttendanceCheckOutView | dynamic or none
api/v1/companies/<int:company_id>/hrms/attendance/regularizations/ | ['GET', 'POST'] | apps.hrms.views.AttendanceRegularizationListCreateView | AttendanceRegularizationSerializer
api/v1/companies/<int:company_id>/hrms/attendance/regularizations/<int:reg_id>/decision/ | ['POST'] | apps.hrms.views.AttendanceRegularizationDecisionView | dynamic or none
api/v1/companies/<int:company_id>/hrms/leave-requests/ | ['GET', 'POST'] | apps.hrms.views.LeaveRequestListCreateView | LeaveRequestSerializer
api/v1/companies/<int:company_id>/hrms/leave-requests/<int:request_id>/decision/ | ['POST'] | apps.hrms.views.LeaveRequestDecisionView | dynamic or none
api/v1/companies/<int:company_id>/hrms/leave-requests/<int:request_id>/cancel/ | ['POST'] | apps.hrms.views.LeaveRequestCancelView | dynamic or none
api/v1/companies/<int:company_id>/hrms/salary-structures/ | ['GET', 'POST'] | apps.hrms.views.SalaryStructureListCreateView | SalaryStructureSerializer
api/v1/companies/<int:company_id>/hrms/salary-structures/<int:pk>/ | ['GET', 'PUT', 'PATCH', 'DELETE'] | apps.hrms.views.SalaryStructureDetailView | SalaryStructureSerializer
api/v1/companies/<int:company_id>/hrms/payroll/records/ | ['GET'] | apps.hrms.views.PayrollRecordListView | PayrollRecordSerializer
api/v1/companies/<int:company_id>/hrms/payroll/process/ | ['POST'] | apps.hrms.views.PayrollProcessView | dynamic or none
api/v1/companies/<int:company_id>/hrms/payroll/mark-paid/ | ['POST'] | apps.hrms.views.PayrollMarkPaidView | dynamic or none
api/v1/companies/<int:company_id>/hrms/payroll/mark-unpaid/ | ['POST'] | apps.hrms.views.PayrollMarkUnpaidView | dynamic or none
api/v1/permissions/ | ['GET'] | apps.permissions.views.PermissionCatalogView | PermissionDefinitionSerializer
api/v1/stores/ | ['GET', 'POST'] | apps.stores.views.StoreListCreateView | dynamic or none
api/v1/stores/mine/ | ['GET'] | apps.stores.views.MyStoresView | dynamic or none
api/v1/stores/<int:store_id>/ | ['GET', 'PATCH'] | apps.stores.views.StoreDetailView | dynamic or none
api/v1/stores/<int:store_id>/activate/ | ['POST'] | apps.stores.views.StoreActivateView | dynamic or none
api/v1/stores/<int:store_id>/deactivate/ | ['POST'] | apps.stores.views.StoreDeactivateView | dynamic or none
api/v1/stores/<int:store_id>/my-permissions/ | ['GET'] | apps.permissions.views.MyStorePermissionsView | dynamic or none
api/v1/stores/<int:store_id>/overview/ | ['GET'] | apps.stores.views.StoreOverviewView | dynamic or none
api/v1/stores/<int:store_id>/summary/ | ['GET'] | apps.stores.views.StoreSummaryView | dynamic or none
api/v1/stores/<int:store_id>/roles/ | ['GET', 'POST'] | apps.permissions.views.StoreRoleListCreateView | dynamic or none
api/v1/stores/<int:store_id>/roles/<int:role_id>/ | ['GET', 'PATCH'] | apps.permissions.views.StoreRoleDetailView | dynamic or none
api/v1/stores/<int:store_id>/roles/<int:role_id>/activate/ | ['POST'] | apps.permissions.views.StoreRoleActivateView | dynamic or none
api/v1/stores/<int:store_id>/roles/<int:role_id>/deactivate/ | ['POST'] | apps.permissions.views.StoreRoleDeactivateView | dynamic or none
api/v1/stores/<int:store_id>/roles/<int:role_id>/permissions/ | ['PUT'] | apps.permissions.views.StoreRolePermissionsView | dynamic or none
api/v1/stores/<int:store_id>/memberships/ | ['GET', 'POST'] | apps.stores.views.StoreMembershipListCreateView | dynamic or none
api/v1/stores/<int:store_id>/memberships/<int:membership_id>/deactivate/ | ['POST'] | apps.stores.views.StoreMembershipDeactivateView | dynamic or none
api/v1/stores/<int:store_id>/memberships/<int:membership_id>/roles/ | ['GET', 'POST'] | apps.stores.views.StoreRoleAssignmentListCreateView | dynamic or none
api/v1/stores/<int:store_id>/memberships/<int:membership_id>/roles/<int:assignment_id>/deactivate/ | ['POST'] | apps.stores.views.StoreRoleAssignmentDeactivateView | dynamic or none
api/v1/stores/<int:store_id>/locations/ | ['GET', 'POST'] | apps.stores.views.StorageLocationListCreateView | dynamic or none
api/v1/stores/<int:store_id>/locations/<int:location_id>/ | ['GET', 'PATCH'] | apps.stores.views.StorageLocationDetailView | dynamic or none
api/v1/stores/<int:store_id>/locations/<int:location_id>/activate/ | ['POST'] | apps.stores.views.StorageLocationActivateView | dynamic or none
api/v1/stores/<int:store_id>/locations/<int:location_id>/deactivate/ | ['POST'] | apps.stores.views.StorageLocationDeactivateView | dynamic or none
api/v1/stores/<int:store_id>/materials/<int:material_id>/reorder-setting/ | ['GET', 'PUT'] | apps.catalog.views.MaterialReorderSettingView | dynamic or none
api/v1/stores/<int:store_id>/material-requisitions/ | ['GET', 'POST'] | apps.material_requisitions.views.MaterialRequisitionListCreateView | dynamic or none
api/v1/stores/<int:store_id>/material-requisitions/<int:requisition_id>/ | ['GET', 'PATCH'] | apps.material_requisitions.views.MaterialRequisitionDetailView | dynamic or none
api/v1/stores/<int:store_id>/material-requisitions/<int:requisition_id>/submit/ | ['POST'] | apps.material_requisitions.views.MaterialRequisitionSubmitView | dynamic or none
api/v1/stores/<int:store_id>/batch-plans/<int:plan_id>/requisition-status/ | ['GET'] | apps.material_requisitions.views.BatchPlanRequisitionStatusView | dynamic or none
api/v1/stores/<int:store_id>/material-requisitions/<int:requisition_id>/approve/ | ['POST'] | apps.material_requisitions.views.MaterialRequisitionApproveView | dynamic or none
api/v1/stores/<int:store_id>/material-requisitions/<int:requisition_id>/reject/ | ['POST'] | apps.material_requisitions.views.MaterialRequisitionRejectView | dynamic or none
api/v1/stores/<int:store_id>/material-requisitions/<int:requisition_id>/revise/ | ['POST'] | apps.material_requisitions.views.MaterialRequisitionReviseView | dynamic or none
api/v1/stores/<int:store_id>/purchase-orders/ | ['GET', 'POST'] | apps.purchasing.store_views.StorePurchaseOrderListCreateView | dynamic or none
api/v1/stores/<int:store_id>/purchase-orders/<int:order_id>/ | ['GET', 'PATCH'] | apps.purchasing.store_views.StorePurchaseOrderDetailView | dynamic or none
api/v1/stores/<int:store_id>/purchase-orders/<int:order_id>/issue/ | ['POST'] | apps.purchasing.store_views.StorePurchaseOrderIssueView | dynamic or none
api/v1/stores/<int:store_id>/purchase-orders/<int:order_id>/cancel/ | ['POST'] | apps.purchasing.store_views.StorePurchaseOrderCancelView | dynamic or none
api/v1/stores/<int:store_id>/purchasing-suppliers/ | ['GET'] | apps.purchasing.store_views.StorePurchasingSupplierListView | dynamic or none
api/v1/stores/<int:store_id>/goods-receipts/ | ['GET', 'POST'] | apps.receiving.views.GoodsReceiptListCreateView | dynamic or none
api/v1/stores/<int:store_id>/goods-receipts/eligible-purchase-orders/ | ['GET'] | apps.receiving.views.EligiblePurchaseOrdersView | EligiblePurchaseOrderSerializer
api/v1/stores/<int:store_id>/goods-receipts/<int:receipt_id>/ | ['GET', 'PATCH'] | apps.receiving.views.GoodsReceiptDetailView | dynamic or none
api/v1/stores/<int:store_id>/goods-receipts/<int:receipt_id>/post/ | ['POST'] | apps.receiving.views.GoodsReceiptPostView | dynamic or none
api/v1/stores/<int:store_id>/goods-receipts/<int:receipt_id>/cancel/ | ['POST'] | apps.receiving.views.GoodsReceiptCancelView | dynamic or none
api/v1/stores/<int:store_id>/incoming-inspections/ | ['GET', 'POST'] | apps.quality.views.IncomingInspectionListCreateView | dynamic or none
api/v1/stores/<int:store_id>/incoming-inspections/eligible-receipt-lines/ | ['GET'] | apps.quality.views.EligibleReceiptLinesView | EligibleReceiptLineSerializer
api/v1/stores/<int:store_id>/incoming-inspections/<int:inspection_id>/ | ['GET', 'PATCH'] | apps.quality.views.IncomingInspectionDetailView | dynamic or none
api/v1/stores/<int:store_id>/incoming-inspections/<int:inspection_id>/submit/ | ['POST'] | apps.quality.views.IncomingInspectionSubmitView | dynamic or none
api/v1/stores/<int:store_id>/incoming-inspections/<int:inspection_id>/cancel/ | ['POST'] | apps.quality.views.IncomingInspectionCancelView | dynamic or none
api/v1/companies/<int:company_id>/control-samples/pending-batches/ | ['GET'] | apps.quality.control_sample_views.PendingRetentionBatchView | dynamic or none
api/v1/companies/<int:company_id>/control-samples/ | ['GET', 'POST'] | apps.quality.control_sample_views.ControlSampleListCreateView | dynamic or none
api/v1/companies/<int:company_id>/control-samples/<int:sample_id>/ | ['GET', 'PATCH', 'DELETE'] | apps.quality.control_sample_views.ControlSampleDetailView | dynamic or none
api/v1/companies/<int:company_id>/control-samples/<int:sample_id>/dispose/ | ['POST'] | apps.quality.control_sample_views.ControlSampleDisposeView | dynamic or none
api/v1/companies/<int:company_id>/finished-goods/ | ['GET', 'POST'] | apps.quality.finished_goods_views.FinishedGoodsListView | dynamic or none
api/v1/companies/<int:company_id>/finished-goods/<int:stock_id>/bay/ | ['PATCH'] | apps.quality.finished_goods_views.FinishedGoodsBayView | dynamic or none
api/v1/companies/<int:company_id>/finished-goods/<int:stock_id>/allocations/ | ['POST'] | apps.quality.finished_goods_views.FinishedGoodsAllocationView | dynamic or none
api/v1/companies/<int:company_id>/batch-quality/ | ['GET', 'POST'] | apps.quality.batch_quality_views.BatchQualityCaseListCreateView | dynamic or none
api/v1/companies/<int:company_id>/batch-quality/<int:case_id>/ | ['GET'] | apps.quality.batch_quality_views.BatchQualityCaseDetailView | dynamic or none
api/v1/companies/<int:company_id>/batch-quality/<int:case_id>/qc-decisions/ | ['POST'] | apps.quality.batch_quality_views.BatchQualityQcDecisionView | dynamic or none
api/v1/companies/<int:company_id>/batch-quality/<int:case_id>/qa-release/ | ['POST'] | apps.quality.batch_quality_views.BatchQualityQaReleaseView | dynamic or none
api/v1/companies/<int:company_id>/batch-quality/<int:case_id>/coa/ | ['POST'] | apps.quality.batch_quality_views.BatchQualityCoaView | dynamic or none
api/v1/companies/<int:company_id>/batch-quality/<int:case_id>/coa-decisions/ | ['POST'] | apps.quality.batch_quality_views.BatchQualityCoaDecisionView | dynamic or none
api/v1/companies/<int:company_id>/batch-quality/<int:case_id>/packaging-complete/ | ['POST'] | apps.quality.batch_quality_views.BatchQualityPackagingCompleteView | dynamic or none
api/v1/companies/<int:company_id>/batch-quality/<int:case_id>/packaging-decisions/ | ['POST'] | apps.quality.batch_quality_views.BatchQualityPackagingDecisionView | dynamic or none
api/v1/companies/<int:company_id>/documents/summary/ | ['GET'] | apps.quality.document_views.DocumentSummaryView | dynamic or none
api/v1/companies/<int:company_id>/documents/eligible-batches/ | ['GET'] | apps.quality.document_views.EligibleBatchesView | dynamic or none
api/v1/companies/<int:company_id>/documents/bmr/ | ['GET', 'POST'] | apps.quality.document_views.BMRDocumentListView | dynamic or none
api/v1/companies/<int:company_id>/documents/bmr/<int:attachment_id>/ | ['GET'] | apps.quality.document_views.BMRDocumentDetailView | dynamic or none
api/v1/companies/<int:company_id>/documents/bmr/<int:attachment_id>/download/ | ['GET'] | apps.quality.document_views.BMRDocumentDownloadView | dynamic or none
api/v1/companies/<int:company_id>/documents/bmr/<int:attachment_id>/versions/ | ['GET'] | apps.quality.document_views.BMRDocumentVersionsView | dynamic or none
api/v1/companies/<int:company_id>/documents/coa/ | ['GET', 'POST'] | apps.quality.document_views.COADocumentListView | dynamic or none
api/v1/companies/<int:company_id>/documents/coa/<int:coa_id>/ | ['GET'] | apps.quality.document_views.COADocumentDetailView | dynamic or none
api/v1/companies/<int:company_id>/documents/coa/<int:coa_id>/download/ | ['GET'] | apps.quality.document_views.COADocumentDownloadView | dynamic or none
api/v1/companies/<int:company_id>/documents/coa/<int:coa_id>/approve/ | ['POST'] | apps.quality.document_views.COADocumentApproveView | dynamic or none
api/v1/companies/<int:company_id>/documents/coa/<int:coa_id>/reject/ | ['POST'] | apps.quality.document_views.COADocumentRejectView | dynamic or none
api/v1/companies/<int:company_id>/documents/coa/<int:coa_id>/versions/ | ['GET'] | apps.quality.document_views.COADocumentVersionsView | dynamic or none
api/v1/companies/<int:company_id>/qc-slips/ | ['GET', 'POST'] | apps.quality.qc_slip_views.QcSlipRecordListCreateView | dynamic or none
api/v1/companies/<int:company_id>/qc-slips/<str:order_id>/status/ | ['POST'] | apps.quality.qc_slip_views.QcSlipStatusUpdateView | dynamic or none
api/v1/companies/slips/ | ['GET', 'POST'] | apps.quality.qc_slip_views.QcSlipRecordListCreateView | dynamic or none
api/v1/companies/slips/<str:order_id>/status/ | ['POST'] | apps.quality.qc_slip_views.QcSlipStatusUpdateView | dynamic or none
api/v1/qc/<int:company_id>/qc-slips/ | ['GET', 'POST'] | apps.quality.qc_slip_views.QcSlipRecordListCreateView | dynamic or none
api/v1/qc/<int:company_id>/qc-slips/<str:order_id>/status/ | ['POST'] | apps.quality.qc_slip_views.QcSlipStatusUpdateView | dynamic or none
api/v1/qc/slips/ | ['GET', 'POST'] | apps.quality.qc_slip_views.QcSlipRecordListCreateView | dynamic or none
api/v1/qc/slips/<str:order_id>/status/ | ['POST'] | apps.quality.qc_slip_views.QcSlipStatusUpdateView | dynamic or none
api/v1/stores/<int:store_id>/material-stock-summary/ | ['GET'] | apps.stock_movements.views.MaterialStockSummaryView | dynamic or none
api/v1/stores/<int:store_id>/stock-movements/ | ['GET'] | apps.stock_movements.views.StockMovementListView | StockMovementSerializer
api/v1/stores/<int:store_id>/stock-balances/ | ['GET'] | apps.stock_movements.views.StockBalanceListView | StockBalanceSerializer
api/v1/stores/<int:store_id>/materials/<int:material_id>/register/ | ['GET'] | apps.stock_movements.views.MaterialRegisterView | StockMovementSerializer
api/v1/stores/<int:store_id>/material-issues/available/ | ['GET'] | apps.stock_movements.views.AvailableToIssueView | dynamic or none
api/v1/stores/<int:store_id>/material-issues/ | ['GET', 'POST'] | apps.stock_movements.views.MaterialIssueListCreateView | dynamic or none
api/v1/stores/<int:store_id>/material-issues/<int:issue_id>/ | ['GET', 'PATCH'] | apps.stock_movements.views.MaterialIssueDetailView | dynamic or none
api/v1/stores/<int:store_id>/material-issues/<int:issue_id>/post/ | ['POST'] | apps.stock_movements.views.MaterialIssuePostView | dynamic or none
api/v1/stores/<int:store_id>/material-issues/<int:issue_id>/cancel/ | ['POST'] | apps.stock_movements.views.MaterialIssueCancelView | dynamic or none
api/v1/stores/<int:store_id>/material-issue-movements/ | ['GET'] | apps.stock_movements.views.MaterialIssueMovementListView | MaterialIssueMovementSerializer
api/v1/stores/<int:store_id>/production-custody/ | ['GET'] | apps.stock_movements.views.ProductionCustodyListView | dynamic or none
api/v1/stores/<int:store_id>/production-custody/<int:custody_id>/ | ['GET'] | apps.stock_movements.views.ProductionCustodyDetailView | dynamic or none
api/v1/stores/<int:store_id>/production-custody/<int:custody_id>/consume/ | ['POST'] | apps.stock_movements.views.ProductionCustodyConsumeView | dynamic or none
api/v1/stores/<int:store_id>/production-custody/<int:custody_id>/classify-defect/ | ['POST'] | apps.stock_movements.views.ProductionCustodyClassifyDefectView | dynamic or none
api/v1/stores/<int:store_id>/production-custody/<int:custody_id>/return/ | ['POST'] | apps.stock_movements.views.ProductionCustodyReturnView | dynamic or none
api/v1/stores/<int:store_id>/production-custody/<int:custody_id>/dispose/ | ['POST'] | apps.stock_movements.views.ProductionCustodyDisposeView | dynamic or none
api/v1/stores/<int:store_id>/material-returns/ | ['GET'] | apps.stock_movements.views.MaterialReturnListView | MaterialReturnSerializer
api/v1/stores/<int:store_id>/material-returns/<int:return_id>/disposition/ | ['POST'] | apps.stock_movements.views.MaterialReturnDispositionView | dynamic or none
api/v1/stores/<int:store_id>/stock-movements/<int:movement_id>/quality-status/ | ['POST'] | apps.stock_movements.views.LotQualityStatusView | dynamic or none
api/v1/stores/<int:store_id>/physical-count-drafts/ | ['GET', 'POST'] | apps.stock_movements.views.PhysicalCountDraftListCreateView | dynamic or none
api/v1/stores/<int:store_id>/cutover-stock-drafts/ | ['GET', 'POST'] | apps.stock_movements.views.CutoverStockDraftListCreateView | dynamic or none
api/v1/stores/<int:store_id>/preparations/ | ['GET', 'POST'] | apps.store_preparation.views.StorePreparationListCreateView | dynamic or none
api/v1/stores/<int:store_id>/preparations/<int:preparation_id>/ | ['GET', 'PATCH'] | apps.store_preparation.views.StorePreparationDetailView | dynamic or none
api/v1/suppliers/ | ['GET', 'POST'] | apps.suppliers.views.SupplierListCreateView | dynamic or none
api/v1/suppliers/<int:supplier_id>/ | ['GET', 'PATCH', 'DELETE'] | apps.suppliers.views.SupplierDetailView | dynamic or none
api/v1/suppliers/<int:supplier_id>/activate/ | ['POST'] | apps.suppliers.views.SupplierActivateView | dynamic or none
api/v1/suppliers/<int:supplier_id>/deactivate/ | ['POST'] | apps.suppliers.views.SupplierDeactivateView | dynamic or none
api/v1/users/ | ['GET', 'POST'] | apps.users.views.UserListCreateView | dynamic or none
api/v1/users/<int:user_id>/ | ['GET', 'PATCH'] | apps.users.views.UserDetailView | dynamic or none
api/v1/users/<int:user_id>/activate/ | ['POST'] | apps.users.views.UserActivateView | dynamic or none
api/v1/users/<int:user_id>/deactivate/ | ['POST'] | apps.users.views.UserDeactivateView | dynamic or none
api/v1/users/<int:user_id>/set-password/ | ['POST'] | apps.users.views.UserSetPasswordView | dynamic or none
api/v1/users/<int:user_id>/memberships/ | ['GET', 'POST'] | apps.users.views.MembershipListCreateView | dynamic or none
api/v1/users/<int:user_id>/memberships/<int:membership_id>/deactivate/ | ['POST'] | apps.users.views.MembershipDeactivateView | dynamic or none
api/v1/users/<int:user_id>/memberships/<int:membership_id>/roles/ | ['GET', 'POST'] | apps.users.views.RoleAssignmentListCreateView | dynamic or none
api/v1/users/<int:user_id>/memberships/<int:membership_id>/roles/<int:assignment_id>/deactivate/ | ['POST'] | apps.users.views.RoleAssignmentDeactivateView | dynamic or none
^media/(?P<path>.*)$ | [] | django.views.static.serve | dynamic or none
~~~
## Model fields and relationships
~~~text
audit.AuditLog audit_auditlog
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  actor ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  action CharField null=False blank=False unique=False indexed=False default=False
  target_type CharField null=False blank=False unique=False indexed=False default=False
  target_id BigIntegerField null=False blank=False unique=False indexed=False default=False
  company ForeignKey null=True blank=True unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  store ForeignKey null=True blank=True unique=False indexed=True default=False target=stores.SharedStore on_delete=PROTECT
  before JSONField null=True blank=True unique=False indexed=False default=False
  after JSONField null=True blank=True unique=False indexed=False default=False
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes: <Index: fields=['target_type', 'target_id'] name='audit_audit_target__2d648a_idx'> <Index: fields=['action'] name='audit_audit_action_86e815_idx'>
batch_plans.BatchPlan batch_plans_batchplan
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  sales_order_line ForeignKey null=False blank=False unique=False indexed=True default=False target=sales_orders.SalesOrderLine on_delete=PROTECT
  formula_revision ForeignKey null=False blank=False unique=False indexed=True default=False target=formulas.FormulaRevision on_delete=PROTECT
  target_output_quantity DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  planned_manufacturing_date DateField null=True blank=True unique=False indexed=False default=False
  packing_size_note CharField null=False blank=True unique=False indexed=False default=False
  notes CharField null=False blank=True unique=False indexed=False default=False
  planned_pack_quantity DecimalField null=True blank=True unique=False indexed=False default=False precision=14,3
  packing_content_quantity DecimalField null=True blank=True unique=False indexed=False default=False precision=14,3
  packing_content_uom ForeignKey null=True blank=True unique=False indexed=True default=False target=catalog.UnitOfMeasure on_delete=PROTECT
  status CharField null=False blank=False unique=False indexed=False default=True choices=[('DRAFT', 'Draft')]
  mrp_for_printing DecimalField null=True blank=True unique=False indexed=False default=False precision=14,2
  printing_status_note CharField null=False blank=True unique=False indexed=False default=True
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  created_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  source_order_reference_snapshot CharField null=False blank=False unique=False indexed=False default=False
  source_line_number_snapshot PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  product_id_snapshot PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  product_code_snapshot CharField null=False blank=False unique=False indexed=False default=False
  product_name_snapshot CharField null=False blank=False unique=False indexed=False default=False
  output_uom_id_snapshot PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  output_uom_code_snapshot CharField null=False blank=False unique=False indexed=False default=False
  output_uom_name_snapshot CharField null=False blank=False unique=False indexed=False default=False
  pack_uom_id_snapshot PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  pack_uom_code_snapshot CharField null=False blank=False unique=False indexed=False default=False
  pack_uom_name_snapshot CharField null=False blank=False unique=False indexed=False default=False
  formula_id_snapshot PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  formula_code_snapshot CharField null=False blank=False unique=False indexed=False default=False
  formula_name_snapshot CharField null=False blank=False unique=False indexed=False default=False
  formula_revision_number_snapshot PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  formula_base_output_quantity_snapshot DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  source_snapshots JSONField null=False blank=True unique=False indexed=False default=True
  constraints: <CheckConstraint: condition=(AND: ('target_output_quantity__gt', 0)) name='batch_plan_target_output_positive'> <CheckConstraint: condition=(OR: ('planned_pack_quantity__isnull', True), ('planned_pack_quantity__gt', 0)) name='batch_plan_planned_pack_quantity_positive_when_set'> <CheckConstraint: condition=(OR: ('packing_content_quantity__isnull', True), ('packing_content_quantity__gt', 0)) name='batch_plan_packing_content_quantity_positive_when_set'> unique_together: ()
  indexes:
batch_plans.BatchNumberSequenceCounter batch_plans_batchnumbersequencecounter
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  operating_company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  client_code_snapshot CharField null=False blank=False unique=False indexed=False default=False
  allocation_year PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  last_sequence PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('operating_company', 'client_code_snapshot', 'allocation_year') name='unique_batch_number_counter_namespace'> unique_together: ()
  indexes:
batch_plans.BatchNumberAllocation batch_plans_batchnumberallocation
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  batch_plan OneToOneField null=False blank=False unique=True indexed=True default=False target=batch_plans.BatchPlan on_delete=PROTECT
  operating_company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  number CharField null=False blank=False unique=False indexed=False default=False
  client_code_snapshot CharField null=False blank=False unique=False indexed=False default=False
  allocation_year PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  sequence_value PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  numbered_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  numbered_at DateTimeField null=False blank=False unique=False indexed=False default=False
  allocation_timezone CharField null=False blank=False unique=False indexed=False default=False
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('operating_company', 'client_code_snapshot', 'allocation_year', 'sequence_value') name='unique_batch_number_sequence_per_namespace'> unique_together: ()
  indexes:
catalog.UnitOfMeasure catalog_unitofmeasure
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  code CharField null=False blank=False unique=True indexed=False default=False
  name CharField null=False blank=False unique=False indexed=False default=False
  dimension CharField null=False blank=False unique=False indexed=False default=False choices=[('MASS', 'Mass'), ('VOLUME', 'Volume'), ('COUNT', 'Count')]
  canonical_factor DecimalField null=True blank=True unique=False indexed=False default=False precision=20,10
  is_active BooleanField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <CheckConstraint: condition=(OR: ('canonical_factor__isnull', True), ('canonical_factor__gt', 0)) name='unit_canonical_factor_positive_when_set'> unique_together: ()
  indexes:
catalog.MaterialCategory catalog_materialcategory
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  code CharField null=False blank=False unique=True indexed=False default=False
  name CharField null=False blank=False unique=False indexed=False default=False
  description TextField null=False blank=True unique=False indexed=False default=False
  is_active BooleanField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
catalog.Material catalog_material
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  code CharField null=False blank=False unique=True indexed=False default=False
  name CharField null=False blank=False unique=False indexed=False default=False
  description TextField null=False blank=True unique=False indexed=False default=False
  kind CharField null=False blank=False unique=False indexed=False default=False choices=[('RAW_MATERIAL', 'Raw material'), ('PACKAGING_MATERIAL', 'Packaging material'), ('MOTHER_TINCTURE', 'Mother Tincture')]
  category ForeignKey null=True blank=True unique=False indexed=True default=False target=catalog.MaterialCategory on_delete=PROTECT
  base_unit ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.UnitOfMeasure on_delete=PROTECT
  default_container_type ForeignKey null=True blank=True unique=False indexed=True default=False target=receiving.ContainerType on_delete=PROTECT
  alcohol_percentage DecimalField null=True blank=True unique=False indexed=False default=True precision=5,2
  is_active BooleanField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
catalog.MaterialReorderSetting catalog_materialreordersetting
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  store ForeignKey null=False blank=False unique=False indexed=True default=False target=stores.SharedStore on_delete=CASCADE
  material ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.Material on_delete=CASCADE
  reorder_level DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  updated_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('store', 'material') name='unique_store_material_reorder_setting'> <CheckConstraint: condition=(AND: ('reorder_level__gte', 0)) name='material_reorder_level_nonnegative'> unique_together: ()
  indexes:
catalog.ProductType catalog_producttype
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  name CharField null=False blank=False unique=True indexed=False default=False
  is_active BooleanField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
companies.Company companies_company
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  code CharField null=False blank=False unique=True indexed=False default=False
  legal_name CharField null=False blank=False unique=False indexed=False default=False
  display_name CharField null=False blank=True unique=False indexed=False default=False
  is_active BooleanField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
companies.CompanyMembership companies_companymembership
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  user ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  is_active BooleanField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('user', 'company') name='unique_user_company_membership'> unique_together: ()
  indexes:
customers.Customer customers_customer
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  code CharField null=False blank=False unique=False indexed=False default=False
  name CharField null=False blank=False unique=False indexed=False default=False
  contact_person CharField null=False blank=True unique=False indexed=False default=False
  email CharField null=False blank=True unique=False indexed=False default=False
  phone CharField null=False blank=True unique=False indexed=False default=False
  city CharField null=False blank=True unique=False indexed=False default=False
  gst_number CharField null=False blank=True unique=False indexed=False default=False
  billing_address TextField null=False blank=True unique=False indexed=False default=False
  shipping_address TextField null=False blank=True unique=False indexed=False default=False
  notes TextField null=False blank=True unique=False indexed=False default=False
  is_active BooleanField null=False blank=False unique=False indexed=False default=True
  created_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  constraints: <UniqueConstraint: fields=('company', 'code') name='unique_customer_company_code'> unique_together: ()
  indexes:
formula_imports.FormulaImportBatch formula_imports_formulaimportbatch
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  created_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  status CharField null=False blank=False unique=False indexed=False default=True choices=[('PREVIEWED', 'Previewed'), ('COMMITTED', 'Committed')]
  source_filename CharField null=False blank=True unique=False indexed=False default=True
  source_checksum CharField null=False blank=False unique=False indexed=False default=False
  total_rows PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  valid_rows PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  invalid_rows PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  total_groups PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  valid_groups PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  invalid_groups PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  eligible_for_commit BooleanField null=False blank=False unique=False indexed=False default=True
  file_errors JSONField null=False blank=True unique=False indexed=False default=True
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  previewed_at DateTimeField null=False blank=True unique=False indexed=False default=False
  expires_at DateTimeField null=False blank=False unique=False indexed=False default=False
  committed_at DateTimeField null=True blank=True unique=False indexed=False default=False
  committed_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  created_formulas JSONField null=True blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
formula_imports.FormulaImportGroup formula_imports_formulaimportgroup
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  batch ForeignKey null=False blank=False unique=False indexed=True default=False target=formula_imports.FormulaImportBatch on_delete=CASCADE
  group_number PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  formula_code CharField null=False blank=True unique=False indexed=False default=True
  formula_name CharField null=False blank=True unique=False indexed=False default=True
  product_code CharField null=False blank=True unique=False indexed=False default=True
  resolved_product_id PositiveIntegerField null=True blank=True unique=False indexed=False default=False
  base_output_quantity DecimalField null=True blank=True unique=False indexed=False default=False precision=14,3
  output_uom_code CharField null=False blank=True unique=False indexed=False default=True
  resolved_output_uom_id PositiveIntegerField null=True blank=True unique=False indexed=False default=False
  formula_notes CharField null=False blank=True unique=False indexed=False default=True
  revision_notes CharField null=False blank=True unique=False indexed=False default=True
  is_valid BooleanField null=False blank=False unique=False indexed=False default=True
  errors JSONField null=False blank=True unique=False indexed=False default=True
  constraints: <UniqueConstraint: fields=('batch', 'group_number') name='unique_formula_import_group_number'> unique_together: ()
  indexes:
formula_imports.FormulaImportLine formula_imports_formulaimportline
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  group ForeignKey null=False blank=False unique=False indexed=True default=False target=formula_imports.FormulaImportGroup on_delete=CASCADE
  line_number PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  file_row_number PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  material_code CharField null=False blank=True unique=False indexed=False default=True
  resolved_material_id PositiveIntegerField null=True blank=True unique=False indexed=False default=False
  material_quantity DecimalField null=True blank=True unique=False indexed=False default=False precision=14,3
  is_valid BooleanField null=False blank=False unique=False indexed=False default=True
  errors JSONField null=False blank=True unique=False indexed=False default=True
  constraints: <UniqueConstraint: fields=('group', 'line_number') name='unique_formula_import_line_number'> unique_together: ()
  indexes:
formulas.Formula formulas_formula
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  product ForeignKey null=False blank=False unique=False indexed=True default=False target=products.Product on_delete=PROTECT
  code CharField null=False blank=False unique=False indexed=False default=False
  name CharField null=False blank=False unique=False indexed=False default=False
  notes CharField null=False blank=True unique=False indexed=False default=False
  latest_revision_number PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  created_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('company', 'code') name='unique_formula_company_code'> unique_together: ()
  indexes:
formulas.FormulaRevision formulas_formularevision
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  formula ForeignKey null=False blank=False unique=False indexed=True default=False target=formulas.Formula on_delete=CASCADE
  revision_number PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  status CharField null=False blank=False unique=False indexed=False default=True choices=[('DRAFT', 'Draft'), ('SUBMITTED', 'Submitted'), ('APPROVED', 'Approved')]
  base_output_quantity DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  output_uom ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.UnitOfMeasure on_delete=PROTECT
  notes CharField null=False blank=True unique=False indexed=False default=False
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  created_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  contributor_history_complete BooleanField null=False blank=False unique=False indexed=False default=True
  submitted_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  submitted_at DateTimeField null=True blank=True unique=False indexed=False default=False
  last_rejection_reason CharField null=False blank=True unique=False indexed=False default=True
  last_rejected_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  last_rejected_at DateTimeField null=True blank=True unique=False indexed=False default=False
  approved_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  approved_at DateTimeField null=True blank=True unique=False indexed=False default=False
  approval_remarks CharField null=False blank=True unique=False indexed=False default=True
  approval_policy_version PositiveIntegerField null=True blank=True unique=False indexed=False default=False
  approval_policy_snapshot JSONField null=True blank=True unique=False indexed=False default=False
  approved_identity_snapshot JSONField null=True blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('formula', 'revision_number') name='unique_formula_revision_number'> <CheckConstraint: condition=(AND: ('base_output_quantity__gt', 0)) name='formula_revision_base_output_positive'> unique_together: ()
  indexes:
formulas.FormulaRevisionContributor formulas_formularevisioncontributor
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  revision ForeignKey null=False blank=False unique=False indexed=True default=False target=formulas.FormulaRevision on_delete=CASCADE
  user ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  first_contributed_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('revision', 'user') name='unique_formula_revision_contributor'> unique_together: ()
  indexes:
formulas.FormulaApprovalPolicy formulas_formulaapprovalpolicy
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company OneToOneField null=False blank=False unique=True indexed=True default=False target=companies.Company on_delete=PROTECT
  allow_self_approval BooleanField null=True blank=True unique=False indexed=False default=False
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  created_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: []
  indexes:
formulas.FormulaLine formulas_formulaline
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  revision ForeignKey null=False blank=False unique=False indexed=True default=False target=formulas.FormulaRevision on_delete=CASCADE
  line_number PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  material ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.Material on_delete=PROTECT
  quantity DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  unit ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.UnitOfMeasure on_delete=PROTECT
  notes CharField null=False blank=True unique=False indexed=False default=False
  potency CharField null=False blank=True unique=False indexed=False default=True
  label_claim CharField null=False blank=True unique=False indexed=False default=True
  ar_no CharField null=False blank=True unique=False indexed=False default=True
  calculation_mode CharField null=False blank=False unique=False indexed=False default=True choices=[('AS_PER_FORMULA', 'As per formula'), ('AS_PER_LABEL_CLAIM', 'As per label claim')]
  label_claim_quantity DecimalField null=True blank=True unique=False indexed=False default=False precision=14,3
  label_claim_uom ForeignKey null=True blank=True unique=False indexed=True default=False target=catalog.UnitOfMeasure on_delete=PROTECT
  special_value CharField null=False blank=True unique=False indexed=False default=True
  material_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  material_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  material_kind_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('revision', 'line_number') name='unique_formula_line_number'> <CheckConstraint: condition=(AND: ('quantity__gt', 0)) name='formula_line_quantity_positive'> unique_together: ()
  indexes:
formulas.ProductFormulaSlip formulas_productformulaslip
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=CASCADE
  product ForeignKey null=False blank=False unique=False indexed=True default=False target=products.Product on_delete=CASCADE
  formula_revision ForeignKey null=True blank=True unique=False indexed=True default=False target=formulas.FormulaRevision on_delete=CASCADE
  slip_type CharField null=False blank=False unique=False indexed=True default=False choices=[('RM', 'Raw Material Slip'), ('PM', 'Packing Material Slip')]
  data JSONField null=False blank=False unique=False indexed=False default=True
  updated_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=SET_NULL
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('product', 'formula_revision', 'slip_type') name='unique_product_revision_slip' condition=(AND: ('formula_revision__isnull', False))> <UniqueConstraint: fields=('product', 'slip_type') name='unique_product_no_revision_slip' condition=(AND: ('formula_revision__isnull', True))> unique_together: ()
  indexes:
stores.SharedStore stores_sharedstore
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  code CharField null=False blank=False unique=True indexed=False default=False
  name CharField null=False blank=False unique=False indexed=False default=False
  description TextField null=False blank=True unique=False indexed=False default=False
  is_active BooleanField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
stores.StoreMembership stores_storemembership
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  user ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  store ForeignKey null=False blank=False unique=False indexed=True default=False target=stores.SharedStore on_delete=PROTECT
  is_active BooleanField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('user', 'store') name='unique_user_store_membership'> unique_together: ()
  indexes:
stores.StorageLocation stores_storagelocation
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  store ForeignKey null=False blank=False unique=False indexed=True default=False target=stores.SharedStore on_delete=PROTECT
  code CharField null=False blank=False unique=False indexed=False default=False
  name CharField null=False blank=False unique=False indexed=False default=False
  description TextField null=False blank=True unique=False indexed=False default=False
  is_active BooleanField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('store', 'code') name='unique_store_location_code'> unique_together: ()
  indexes:
material_imports.MaterialImportBatch material_imports_materialimportbatch
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  created_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  status CharField null=False blank=False unique=False indexed=False default=True choices=[('PREVIEWED', 'Previewed'), ('COMMITTED', 'Committed')]
  source_filename CharField null=False blank=True unique=False indexed=False default=True
  source_checksum CharField null=False blank=False unique=False indexed=False default=False
  total_rows PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  valid_rows PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  invalid_rows PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  eligible_for_commit BooleanField null=False blank=False unique=False indexed=False default=True
  file_errors JSONField null=False blank=True unique=False indexed=False default=True
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  previewed_at DateTimeField null=False blank=True unique=False indexed=False default=False
  expires_at DateTimeField null=False blank=False unique=False indexed=False default=False
  committed_at DateTimeField null=True blank=True unique=False indexed=False default=False
  committed_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  created_material_ids JSONField null=True blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
material_imports.MaterialImportRow material_imports_materialimportrow
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  batch ForeignKey null=False blank=False unique=False indexed=True default=False target=material_imports.MaterialImportBatch on_delete=CASCADE
  row_number PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  code CharField null=False blank=True unique=False indexed=False default=True
  name CharField null=False blank=True unique=False indexed=False default=True
  material_type CharField null=False blank=True unique=False indexed=False default=True
  base_unit_code CharField null=False blank=True unique=False indexed=False default=True
  resolved_base_unit_id PositiveIntegerField null=True blank=True unique=False indexed=False default=False
  description CharField null=False blank=True unique=False indexed=False default=True
  is_valid BooleanField null=False blank=False unique=False indexed=False default=True
  errors JSONField null=False blank=True unique=False indexed=False default=True
  constraints: <UniqueConstraint: fields=('batch', 'row_number') name='unique_material_import_row_number'> unique_together: ()
  indexes:
material_requisitions.MaterialRequisition material_requisitions_materialrequisition
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  batch_plan OneToOneField null=False blank=False unique=True indexed=True default=False target=batch_plans.BatchPlan on_delete=PROTECT
  store ForeignKey null=False blank=False unique=False indexed=True default=False target=stores.SharedStore on_delete=PROTECT
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  status CharField null=False blank=False unique=False indexed=False default=True choices=[('DRAFT', 'Draft'), ('SUBMITTED', 'Submitted'), ('APPROVED', 'Approved'), ('REJECTED', 'Rejected')]
  notes CharField null=False blank=True unique=False indexed=False default=False
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  current_round PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  created_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  submitted_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  submitted_at DateTimeField null=True blank=True unique=False indexed=False default=False
  source_plan_version_snapshot PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  source_order_reference_snapshot CharField null=False blank=False unique=False indexed=False default=False
  source_line_number_snapshot PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  product_id_snapshot PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  product_code_snapshot CharField null=False blank=False unique=False indexed=False default=False
  product_name_snapshot CharField null=False blank=False unique=False indexed=False default=False
  formula_id_snapshot PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  formula_code_snapshot CharField null=False blank=False unique=False indexed=False default=False
  formula_name_snapshot CharField null=False blank=False unique=False indexed=False default=False
  formula_revision_id_snapshot PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  formula_revision_number_snapshot PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  formula_revision_version_snapshot PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  formula_base_output_quantity_snapshot DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  output_uom_id_snapshot PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  output_uom_code_snapshot CharField null=False blank=False unique=False indexed=False default=False
  output_uom_name_snapshot CharField null=False blank=False unique=False indexed=False default=False
  target_output_quantity_snapshot DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  constraints: unique_together: ()
  indexes:
material_requisitions.MaterialRequisitionLine material_requisitions_materialrequisitionline
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  requisition ForeignKey null=False blank=False unique=False indexed=True default=False target=material_requisitions.MaterialRequisition on_delete=CASCADE
  line_number PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  material ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.Material on_delete=PROTECT
  unit ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.UnitOfMeasure on_delete=PROTECT
  material_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  material_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  material_kind_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  base_line_quantity_snapshot DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  calculation_snapshot JSONField null=False blank=False unique=False indexed=False default=True
  requested_quantity DecimalField null=True blank=True unique=False indexed=False default=False precision=14,3
  quantity_decision_issue CharField null=False blank=True unique=False indexed=False default=True choices=[('', 'None'), ('QUANTITY_REQUIRES_ROUNDING', 'Requires rounding beyond 3 decimal places'), ('FRACTIONAL_COUNT_QUANTITY', 'Fractional result for a COUNT unit'), ('QUANTITY_OUT_OF_RANGE', 'Exceeds the operational quantity range'), ('LINE_NOT_CALCULATED', 'Could not be calculated')]
  quantity_remark CharField null=False blank=True unique=False indexed=False default=False
  requested_quantity_contributor ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  requested_quantity_contributed_at DateTimeField null=True blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('requisition', 'line_number') name='unique_material_requisition_line_number'> <CheckConstraint: condition=(AND: ('base_line_quantity_snapshot__gt', 0)) name='material_requisition_line_base_quantity_positive'> <CheckConstraint: condition=(OR: ('requested_quantity__isnull', True), ('requested_quantity__gt', 0)) name='material_requisition_line_requested_quantity_positive_when_set'> unique_together: ()
  indexes:
material_requisitions.MaterialRequisitionRound material_requisitions_materialrequisitionround
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  requisition ForeignKey null=False blank=False unique=False indexed=True default=False target=material_requisitions.MaterialRequisition on_delete=CASCADE
  round_number PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  notes_snapshot CharField null=False blank=True unique=False indexed=False default=False
  source_plan_version_snapshot PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  target_output_quantity_snapshot DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  formula_revision_id_snapshot PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  formula_revision_version_snapshot PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  submitted_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  submitted_at DateTimeField null=False blank=False unique=False indexed=False default=False
  outcome CharField null=False blank=False unique=False indexed=False default=True choices=[('PENDING', 'Pending'), ('APPROVED', 'Approved'), ('REJECTED', 'Rejected')]
  decided_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  decided_at DateTimeField null=True blank=True unique=False indexed=False default=False
  rejection_reason CharField null=False blank=True unique=False indexed=False default=False
  contributor_provenance_complete BooleanField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('requisition', 'round_number') name='unique_round_per_material_requisition'> unique_together: ()
  indexes:
material_requisitions.MaterialRequisitionRoundLine material_requisitions_materialrequisitionroundline
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  round ForeignKey null=False blank=False unique=False indexed=True default=False target=material_requisitions.MaterialRequisitionRound on_delete=CASCADE
  line_number PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  material ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.Material on_delete=PROTECT
  unit ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.UnitOfMeasure on_delete=PROTECT
  material_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  material_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  material_kind_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  base_line_quantity_snapshot DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  calculation_snapshot JSONField null=False blank=False unique=False indexed=False default=True
  requested_quantity DecimalField null=True blank=True unique=False indexed=False default=False precision=14,3
  quantity_remark CharField null=False blank=True unique=False indexed=False default=False
  requested_quantity_contributor ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  requested_quantity_contributed_at DateTimeField null=True blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('round', 'line_number') name='unique_material_requisition_round_line_number'> unique_together: ()
  indexes:
permissions.PermissionDefinition permissions_permissiondefinition
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  code CharField null=False blank=False unique=True indexed=False default=False
  name CharField null=False blank=False unique=False indexed=False default=False
  module CharField null=False blank=False unique=False indexed=False default=False
  description TextField null=False blank=True unique=False indexed=False default=False
  scope CharField null=False blank=False unique=False indexed=False default=True choices=[('COMPANY', 'Company'), ('STORE', 'Store')]
  is_active BooleanField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
permissions.CompanyRole permissions_companyrole
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  code CharField null=False blank=False unique=False indexed=False default=False
  name CharField null=False blank=False unique=False indexed=False default=False
  description TextField null=False blank=True unique=False indexed=False default=False
  is_active BooleanField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('company', 'code') name='unique_company_role_code'> unique_together: ()
  indexes:
permissions.MembershipRole permissions_membershiprole
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  membership ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.CompanyMembership on_delete=PROTECT
  role ForeignKey null=False blank=False unique=False indexed=True default=False target=permissions.CompanyRole on_delete=PROTECT
  is_active BooleanField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('membership', 'role') name='unique_membership_role'> unique_together: ()
  indexes:
permissions.StoreRole permissions_storerole
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  store ForeignKey null=False blank=False unique=False indexed=True default=False target=stores.SharedStore on_delete=PROTECT
  code CharField null=False blank=False unique=False indexed=False default=False
  name CharField null=False blank=False unique=False indexed=False default=False
  description TextField null=False blank=True unique=False indexed=False default=False
  is_active BooleanField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('store', 'code') name='unique_store_role_code'> unique_together: ()
  indexes:
permissions.StoreRoleAssignment permissions_storeroleassignment
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  membership ForeignKey null=False blank=False unique=False indexed=True default=False target=stores.StoreMembership on_delete=PROTECT
  role ForeignKey null=False blank=False unique=False indexed=True default=False target=permissions.StoreRole on_delete=PROTECT
  is_active BooleanField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('membership', 'role') name='unique_store_membership_role'> unique_together: ()
  indexes:
product_imports.ProductImportBatch product_imports_productimportbatch
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  created_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  status CharField null=False blank=False unique=False indexed=False default=True choices=[('PREVIEWED', 'Previewed'), ('COMMITTED', 'Committed')]
  source_filename CharField null=False blank=True unique=False indexed=False default=True
  source_checksum CharField null=False blank=False unique=False indexed=False default=False
  total_rows PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  valid_rows PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  invalid_rows PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  eligible_for_commit BooleanField null=False blank=False unique=False indexed=False default=True
  file_errors JSONField null=False blank=True unique=False indexed=False default=True
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  previewed_at DateTimeField null=False blank=True unique=False indexed=False default=False
  expires_at DateTimeField null=False blank=False unique=False indexed=False default=False
  committed_at DateTimeField null=True blank=True unique=False indexed=False default=False
  committed_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  created_product_ids JSONField null=True blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
product_imports.ProductImportRow product_imports_productimportrow
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  batch ForeignKey null=False blank=False unique=False indexed=True default=False target=product_imports.ProductImportBatch on_delete=CASCADE
  row_number PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  code CharField null=False blank=True unique=False indexed=False default=True
  name CharField null=False blank=True unique=False indexed=False default=True
  product_type CharField null=False blank=True unique=False indexed=False default=True
  pack_size CharField null=False blank=True unique=False indexed=False default=True
  bmr_no CharField null=False blank=True unique=False indexed=False default=True
  description CharField null=False blank=True unique=False indexed=False default=True
  sales_uom_code CharField null=False blank=True unique=False indexed=False default=True
  resolved_sales_uom_id PositiveIntegerField null=True blank=True unique=False indexed=False default=False
  is_valid BooleanField null=False blank=False unique=False indexed=False default=True
  errors JSONField null=False blank=True unique=False indexed=False default=True
  constraints: <UniqueConstraint: fields=('batch', 'row_number') name='unique_product_import_row_number'> unique_together: ()
  indexes:
products.Product products_product
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  code CharField null=False blank=False unique=False indexed=False default=False
  name CharField null=False blank=False unique=False indexed=False default=False
  description TextField null=False blank=True unique=False indexed=False default=False
  product_type CharField null=False blank=True unique=False indexed=False default=True
  pack_size CharField null=False blank=True unique=False indexed=False default=True
  bmr_no CharField null=False blank=True unique=False indexed=False default=True
  sales_uom ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.UnitOfMeasure on_delete=PROTECT
  is_active BooleanField null=False blank=False unique=False indexed=False default=True
  created_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  constraints: <UniqueConstraint: fields=('company', 'code') name='unique_product_company_code'> unique_together: ()
  indexes:
purchasing.PurchaseRequest purchasing_purchaserequest
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  reference CharField null=False blank=False unique=True indexed=False default=False
  status CharField null=False blank=False unique=False indexed=False default=True choices=[('DRAFT', 'Draft'), ('SUBMITTED', 'Submitted'), ('APPROVED', 'Approved'), ('REJECTED', 'Rejected'), ('CANCELLED', 'Cancelled')]
  required_by DateField null=True blank=True unique=False indexed=False default=False
  notes CharField null=False blank=True unique=False indexed=False default=False
  created_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  submitted_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  submitted_at DateTimeField null=True blank=True unique=False indexed=False default=False
  cancelled_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  cancelled_at DateTimeField null=True blank=True unique=False indexed=False default=False
  cancellation_reason CharField null=False blank=True unique=False indexed=False default=False
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  current_round PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  current_step PositiveIntegerField null=True blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
purchasing.PurchaseRequestLine purchasing_purchaserequestline
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  purchase_request ForeignKey null=False blank=False unique=False indexed=True default=False target=purchasing.PurchaseRequest on_delete=CASCADE
  line_number PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  material ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.Material on_delete=PROTECT
  quantity DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  unit ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.UnitOfMeasure on_delete=PROTECT
  notes CharField null=False blank=True unique=False indexed=False default=False
  material_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  material_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('purchase_request', 'material') name='unique_material_per_purchase_request'> <CheckConstraint: condition=(AND: ('quantity__gt', 0)) name='purchase_request_line_quantity_positive'> unique_together: ()
  indexes:
purchasing.PurchaseRequestApprovalRound purchasing_purchaserequestapprovalround
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  purchase_request ForeignKey null=False blank=False unique=False indexed=True default=False target=purchasing.PurchaseRequest on_delete=CASCADE
  round_number PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  required_by_snapshot DateField null=True blank=True unique=False indexed=False default=False
  notes_snapshot CharField null=False blank=True unique=False indexed=False default=False
  submitted_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  submitted_at DateTimeField null=False blank=False unique=False indexed=False default=False
  outcome CharField null=False blank=False unique=False indexed=False default=True choices=[('PENDING', 'Pending'), ('APPROVED', 'Approved'), ('REJECTED', 'Rejected'), ('CANCELLED', 'Cancelled')]
  closed_at DateTimeField null=True blank=True unique=False indexed=False default=False
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('purchase_request', 'round_number') name='unique_round_per_purchase_request'> unique_together: ()
  indexes:
purchasing.PurchaseRequestApprovalRoundLine purchasing_purchaserequestapprovalroundline
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  round ForeignKey null=False blank=False unique=False indexed=True default=False target=purchasing.PurchaseRequestApprovalRound on_delete=CASCADE
  line_number PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  material ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.Material on_delete=PROTECT
  quantity DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  unit ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.UnitOfMeasure on_delete=PROTECT
  notes CharField null=False blank=True unique=False indexed=False default=False
  material_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  material_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('round', 'line_number') name='unique_round_line_number'> <CheckConstraint: condition=(AND: ('quantity__gt', 0)) name='purchase_request_round_line_quantity_positive'> unique_together: ()
  indexes:
purchasing.PurchaseRequestApproval purchasing_purchaserequestapproval
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  round ForeignKey null=False blank=False unique=False indexed=True default=False target=purchasing.PurchaseRequestApprovalRound on_delete=CASCADE
  step PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  decision CharField null=False blank=False unique=False indexed=False default=False choices=[('APPROVED', 'Approved'), ('REJECTED', 'Rejected'), ('CANCELLED', 'Cancelled')]
  actor ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  decided_at DateTimeField null=False blank=True unique=False indexed=False default=False
  reason CharField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('round', 'step') name='unique_decision_per_round_step'> unique_together: ()
  indexes:
purchasing.PurchaseOrder purchasing_purchaseorder
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  reference CharField null=False blank=False unique=True indexed=False default=False
  source_purchase_request ForeignKey null=False blank=False unique=False indexed=True default=False target=purchasing.PurchaseRequest on_delete=PROTECT
  supplier ForeignKey null=False blank=False unique=False indexed=True default=False target=suppliers.Supplier on_delete=PROTECT
  status CharField null=False blank=False unique=False indexed=False default=True choices=[('DRAFT', 'Draft'), ('ISSUED', 'Issued'), ('CANCELLED', 'Cancelled')]
  expected_delivery_date DateField null=True blank=True unique=False indexed=False default=False
  notes CharField null=False blank=True unique=False indexed=False default=False
  currency_code CharField null=False blank=False unique=False indexed=False default=False
  created_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  issued_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  issued_at DateTimeField null=True blank=True unique=False indexed=False default=False
  cancelled_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  cancelled_at DateTimeField null=True blank=True unique=False indexed=False default=False
  cancellation_reason CharField null=False blank=True unique=False indexed=False default=False
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  constraints: <UniqueConstraint: fields=('source_purchase_request',) name='one_active_purchase_order_per_purchase_request' condition=(NOT (AND: ('status', 'CANCELLED')))> unique_together: ()
  indexes:
purchasing.PurchaseOrderLine purchasing_purchaseorderline
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  purchase_order ForeignKey null=False blank=False unique=False indexed=True default=False target=purchasing.PurchaseOrder on_delete=CASCADE
  line_number PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  source_round_line ForeignKey null=False blank=False unique=False indexed=True default=False target=purchasing.PurchaseRequestApprovalRoundLine on_delete=PROTECT
  material ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.Material on_delete=PROTECT
  unit ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.UnitOfMeasure on_delete=PROTECT
  quantity DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  unit_price DecimalField null=False blank=False unique=False indexed=False default=True precision=14,4
  line_amount DecimalField null=False blank=False unique=False indexed=False default=True precision=16,2
  material_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  material_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('purchase_order', 'line_number') name='unique_po_line_number'> <UniqueConstraint: fields=('purchase_order', 'source_round_line') name='unique_po_source_round_line'> <CheckConstraint: condition=(AND: ('quantity__gt', 0)) name='po_line_quantity_positive'> <CheckConstraint: condition=(AND: ('unit_price__gte', 0)) name='po_line_unit_price_nonnegative'> unique_together: ()
  indexes:
purchasing.PurchaseOrderIssueSnapshot purchasing_purchaseorderissuesnapshot
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  purchase_order OneToOneField null=False blank=False unique=True indexed=True default=False target=purchasing.PurchaseOrder on_delete=CASCADE
  issued_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  issued_at DateTimeField null=False blank=False unique=False indexed=False default=False
  company_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  company_legal_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  company_display_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  supplier_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  supplier_legal_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  supplier_display_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  supplier_contact_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  supplier_email_snapshot CharField null=False blank=True unique=False indexed=False default=False
  supplier_phone_snapshot CharField null=False blank=True unique=False indexed=False default=False
  supplier_address_line_1_snapshot CharField null=False blank=True unique=False indexed=False default=False
  supplier_address_line_2_snapshot CharField null=False blank=True unique=False indexed=False default=False
  supplier_city_snapshot CharField null=False blank=True unique=False indexed=False default=False
  supplier_state_region_snapshot CharField null=False blank=True unique=False indexed=False default=False
  supplier_postal_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  supplier_country_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  currency_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  subtotal_snapshot DecimalField null=False blank=False unique=False indexed=False default=False precision=16,2
  expected_delivery_date_snapshot DateField null=False blank=False unique=False indexed=False default=False
  notes_snapshot CharField null=False blank=True unique=False indexed=False default=False
  source_purchase_request_reference_snapshot CharField null=False blank=True unique=False indexed=False default=False
  approved_round_number_snapshot PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: []
  indexes:
purchasing.PurchaseOrderIssueLineSnapshot purchasing_purchaseorderissuelinesnapshot
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  issue_snapshot ForeignKey null=False blank=False unique=False indexed=True default=False target=purchasing.PurchaseOrderIssueSnapshot on_delete=CASCADE
  purchase_order_line ForeignKey null=False blank=False unique=False indexed=True default=False target=purchasing.PurchaseOrderLine on_delete=PROTECT
  line_number PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  material_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  material_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  quantity_snapshot DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  unit_price_snapshot DecimalField null=False blank=False unique=False indexed=False default=False precision=14,4
  line_amount_snapshot DecimalField null=False blank=False unique=False indexed=False default=False precision=16,2
  constraints: <UniqueConstraint: fields=('issue_snapshot', 'line_number') name='unique_issue_snapshot_line_number'> unique_together: ()
  indexes:
quality.IncomingInspection quality_incominginspection
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  reference CharField null=False blank=False unique=True indexed=False default=False
  receipt_line ForeignKey null=False blank=False unique=False indexed=True default=False target=receiving.GoodsReceiptLine on_delete=PROTECT
  store ForeignKey null=False blank=False unique=False indexed=True default=False target=stores.SharedStore on_delete=PROTECT
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  material ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.Material on_delete=PROTECT
  unit ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.UnitOfMeasure on_delete=PROTECT
  material_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  material_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  lot_reference_snapshot CharField null=False blank=True unique=False indexed=False default=False
  received_quantity_snapshot DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  status CharField null=False blank=False unique=False indexed=False default=True choices=[('DRAFT', 'Draft'), ('SUBMITTED', 'Submitted'), ('CANCELLED', 'Cancelled')]
  inspection_date DateField null=True blank=True unique=False indexed=False default=False
  notes CharField null=False blank=True unique=False indexed=False default=False
  created_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  submitted_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  submitted_at DateTimeField null=True blank=True unique=False indexed=False default=False
  cancelled_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  cancelled_at DateTimeField null=True blank=True unique=False indexed=False default=False
  cancellation_reason CharField null=False blank=True unique=False indexed=False default=False
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  constraints: <UniqueConstraint: fields=('receipt_line',) name='one_active_incoming_inspection_per_receipt_line' condition=(NOT (AND: ('status', 'CANCELLED')))> unique_together: ()
  indexes:
quality.InspectionObservation quality_inspectionobservation
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  inspection ForeignKey null=False blank=False unique=False indexed=True default=False target=quality.IncomingInspection on_delete=CASCADE
  line_number PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  parameter_name CharField null=False blank=False unique=False indexed=False default=False
  method_reference CharField null=False blank=True unique=False indexed=False default=False
  result CharField null=False blank=True unique=False indexed=False default=False
  result_unit CharField null=False blank=True unique=False indexed=False default=False
  remarks CharField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('inspection', 'line_number') name='unique_inspection_observation_line_number'> unique_together: ()
  indexes:
quality.MaterialSpecification quality_materialspecification
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  material ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.Material on_delete=PROTECT
  code CharField null=False blank=False unique=True indexed=False default=False
  name CharField null=False blank=False unique=False indexed=False default=False
  description TextField null=False blank=True unique=False indexed=False default=False
  latest_revision_number PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  created_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  constraints: unique_together: ()
  indexes:
quality.MaterialSpecificationVersion quality_materialspecificationversion
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  specification ForeignKey null=False blank=False unique=False indexed=True default=False target=quality.MaterialSpecification on_delete=CASCADE
  revision_number PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  status CharField null=False blank=False unique=False indexed=False default=True choices=[('DRAFT', 'Draft')]
  reference_document CharField null=False blank=True unique=False indexed=False default=False
  notes CharField null=False blank=True unique=False indexed=False default=False
  created_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  constraints: <UniqueConstraint: fields=('specification', 'revision_number') name='unique_specification_version_revision'> unique_together: ()
  indexes:
quality.SpecificationTest quality_specificationtest
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  version ForeignKey null=False blank=False unique=False indexed=True default=False target=quality.MaterialSpecificationVersion on_delete=CASCADE
  line_number PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  parameter_name CharField null=False blank=False unique=False indexed=False default=False
  method_reference CharField null=False blank=True unique=False indexed=False default=False
  result_type CharField null=False blank=False unique=False indexed=False default=False choices=[('NUMERIC', 'Numeric'), ('TEXT', 'Text')]
  unit_label CharField null=False blank=True unique=False indexed=False default=False
  acceptance_criteria TextField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('version', 'line_number') name='unique_specification_test_line_number'> unique_together: ()
  indexes:
quality.ControlSample quality_controlsample
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  product ForeignKey null=True blank=True unique=False indexed=True default=False target=products.Product on_delete=PROTECT
  sales_order ForeignKey null=True blank=True unique=False indexed=True default=False target=sales_orders.SalesOrder on_delete=PROTECT
  batch_plan ForeignKey null=True blank=True unique=False indexed=True default=False target=batch_plans.BatchPlan on_delete=PROTECT
  batch_no CharField null=False blank=False unique=False indexed=False default=False
  product_code CharField null=False blank=True unique=False indexed=False default=False
  product_name CharField null=False blank=False unique=False indexed=False default=False
  pack_size CharField null=False blank=True unique=False indexed=False default=False
  sample_qty DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  unit CharField null=False blank=False unique=False indexed=False default=True
  sample_type CharField null=False blank=False unique=False indexed=False default=True choices=[('RETENTION', 'Retention / Control Room'), ('QC_TESTING', 'QC Testing Sample')]
  storage_location CharField null=False blank=True unique=False indexed=False default=False
  ar_no CharField null=False blank=True unique=False indexed=False default=False
  mfg_date DateField null=True blank=True unique=False indexed=False default=False
  exp_date DateField null=True blank=True unique=False indexed=False default=False
  tested_by CharField null=False blank=True unique=False indexed=False default=False
  notes CharField null=False blank=True unique=False indexed=False default=False
  status CharField null=False blank=False unique=False indexed=False default=True choices=[('ACTIVE', 'Active'), ('DUE_DISPOSAL', 'Due for disposal'), ('DISPOSED', 'Disposed')]
  fg_deducted BooleanField null=False blank=False unique=False indexed=False default=True
  created_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  disposed_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  disposed_at DateTimeField null=True blank=True unique=False indexed=False default=False
  disposal_remarks CharField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
quality.BatchQualityCase quality_batchqualitycase
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  batch_plan OneToOneField null=False blank=False unique=True indexed=True default=False target=batch_plans.BatchPlan on_delete=PROTECT
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  batch_number_snapshot CharField null=False blank=False unique=False indexed=False default=False
  product_id_snapshot PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  product_code_snapshot CharField null=False blank=False unique=False indexed=False default=False
  product_name_snapshot CharField null=False blank=False unique=False indexed=False default=False
  stage_status CharField null=False blank=False unique=False indexed=False default=True choices=[('PENDING_QC', 'Pending QC'), ('QC_APPROVED', 'QC Approved'), ('QC_REJECTED', 'QC Rejected'), ('QC_HOLD', 'QC Hold'), ('QA_RELEASED', 'QA Released'), ('QA_REJECTED', 'QA Rejected'), ('QA_HOLD', 'QA Hold'), ('PACKAGING_COMPLETED', 'Packaging Completed'), ('PACKAGING_APPROVED', 'Packaging Approved'), ('PACKAGING_REJECTED', 'Packaging Rejected'), ('PACKAGING_HOLD', 'Packaging Hold'), ('CLOSED', 'Closed')]
  qc_status CharField null=False blank=False unique=False indexed=False default=True choices=[('PENDING', 'Pending'), ('APPROVED', 'Approved'), ('REJECTED', 'Rejected'), ('HOLD', 'Hold'), ('WAITING_DOCUMENT', 'Waiting Document')]
  qa_release_status CharField null=False blank=False unique=False indexed=False default=True choices=[('PENDING', 'Pending'), ('APPROVED', 'Approved'), ('REJECTED', 'Rejected'), ('HOLD', 'Hold'), ('WAITING_DOCUMENT', 'Waiting Document')]
  coa_status CharField null=False blank=False unique=False indexed=False default=True choices=[('PENDING', 'Pending'), ('APPROVED', 'Approved'), ('REJECTED', 'Rejected'), ('HOLD', 'Hold'), ('WAITING_DOCUMENT', 'Waiting Document')]
  coa_document_reference CharField null=False blank=True unique=False indexed=False default=True
  packaging_complete BooleanField null=False blank=False unique=False indexed=False default=True
  packaging_complete_at DateTimeField null=True blank=True unique=False indexed=False default=False
  packaging_complete_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  packaging_qa_status CharField null=False blank=False unique=False indexed=False default=True choices=[('PENDING', 'Pending'), ('APPROVED', 'Approved'), ('REJECTED', 'Rejected'), ('HOLD', 'Hold'), ('WAITING_DOCUMENT', 'Waiting Document')]
  created_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  fg_posted BooleanField null=False blank=False unique=False indexed=False default=True
  constraints: <UniqueConstraint: fields=('batch_plan',) name='unique_batch_quality_case_per_plan'> <UniqueConstraint: fields=('company', 'coa_document_reference') name='unique_company_coa_document_reference' condition=(NOT (AND: ('coa_document_reference', '')))> unique_together: ()
  indexes:
quality.BatchQualityDecision quality_batchqualitydecision
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  quality_case ForeignKey null=False blank=False unique=False indexed=True default=False target=quality.BatchQualityCase on_delete=PROTECT
  decision_type CharField null=False blank=False unique=False indexed=False default=False choices=[('BATCH_QC', 'Batch QC'), ('QA_RELEASE', 'QA Release'), ('COA', 'Certificate of Analysis (COA)'), ('PACKAGING_QA', 'Packaging QA')]
  outcome CharField null=False blank=False unique=False indexed=False default=False choices=[('APPROVED', 'Approved'), ('REJECTED', 'Rejected'), ('HOLD', 'Hold'), ('WAITING_DOCUMENT', 'Waiting Document')]
  previous_status CharField null=False blank=True unique=False indexed=False default=True
  new_status CharField null=False blank=False unique=False indexed=False default=False
  decided_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  decided_at DateTimeField null=False blank=True unique=False indexed=False default=False
  remarks TextField null=False blank=True unique=False indexed=False default=True
  document_reference CharField null=False blank=True unique=False indexed=False default=True
  constraints: unique_together: ()
  indexes:
quality.FinishedGoodsStock quality_finishedgoodsstock
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  quality_case ForeignKey null=False blank=False unique=False indexed=True default=False target=quality.BatchQualityCase on_delete=PROTECT
  batch_plan ForeignKey null=False blank=False unique=False indexed=True default=False target=batch_plans.BatchPlan on_delete=PROTECT
  product ForeignKey null=False blank=False unique=False indexed=True default=False target=products.Product on_delete=PROTECT
  batch_number CharField null=False blank=False unique=False indexed=True default=False
  product_code_snapshot CharField null=False blank=False unique=False indexed=False default=False
  product_name_snapshot CharField null=False blank=False unique=False indexed=False default=False
  quantity DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  unit ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.UnitOfMeasure on_delete=PROTECT
  unit_code_snapshot CharField null=False blank=False unique=False indexed=False default=False
  verified_packed_quantity DecimalField null=True blank=True unique=False indexed=False default=False precision=14,3
  planned_pack_quantity_snapshot DecimalField null=True blank=True unique=False indexed=False default=False precision=14,3
  reconciliation_document_ref CharField null=False blank=True unique=False indexed=False default=True
  tolerance_deviation_percent DecimalField null=True blank=True unique=False indexed=False default=False precision=6,2
  tolerance_justification CharField null=False blank=True unique=False indexed=False default=True
  storage_location CharField null=False blank=True unique=False indexed=False default=True
  remarks CharField null=False blank=True unique=False indexed=False default=True
  posted_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  posted_at DateTimeField null=False blank=False unique=False indexed=False default=False
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  is_reversed BooleanField null=False blank=False unique=False indexed=True default=True
  reversed_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  reversed_at DateTimeField null=True blank=True unique=False indexed=False default=False
  reversal_reason CharField null=False blank=True unique=False indexed=False default=True
  constraints: <CheckConstraint: condition=(AND: ('quantity__gt', 0)) name='finished_goods_stock_quantity_positive'> <UniqueConstraint: fields=('quality_case',) name='unique_active_finished_goods_per_case' condition=(AND: ('is_reversed', False))> unique_together: ()
  indexes:
quality.COADocumentAttachment quality_coadocumentattachment
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  batch_plan ForeignKey null=True blank=True unique=False indexed=True default=False target=batch_plans.BatchPlan on_delete=PROTECT
  quality_case ForeignKey null=True blank=True unique=False indexed=True default=False target=quality.BatchQualityCase on_delete=PROTECT
  batch_number CharField null=False blank=False unique=False indexed=True default=False
  product_name_snapshot CharField null=False blank=False unique=False indexed=False default=False
  product_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  coa_number CharField null=False blank=False unique=False indexed=True default=False
  document_name CharField null=False blank=False unique=False indexed=False default=False
  qc_reference CharField null=False blank=True unique=False indexed=False default=True
  mfg_date DateField null=True blank=True unique=False indexed=False default=False
  expiry_date DateField null=True blank=True unique=False indexed=False default=False
  file FileField null=False blank=False unique=False indexed=False default=False
  file_size PositiveBigIntegerField null=False blank=False unique=False indexed=False default=True
  mime_type CharField null=False blank=True unique=False indexed=False default=False
  sha256_checksum CharField null=False blank=True unique=False indexed=True default=False
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  status CharField null=False blank=False unique=False indexed=False default=True choices=[('DRAFT', 'Draft'), ('PENDING_APPROVAL', 'Pending QA Approval'), ('APPROVED', 'Approved'), ('REJECTED', 'Rejected'), ('ARCHIVED', 'Archived')]
  qc_status CharField null=False blank=False unique=False indexed=False default=True
  qa_status CharField null=False blank=False unique=False indexed=False default=True
  remarks TextField null=False blank=True unique=False indexed=False default=True
  uploaded_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  uploaded_at DateTimeField null=False blank=True unique=False indexed=False default=False
  approved_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  approved_at DateTimeField null=True blank=True unique=False indexed=False default=False
  approval_remarks TextField null=False blank=True unique=False indexed=False default=True
  rejection_reason TextField null=False blank=True unique=False indexed=False default=True
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
quality.QcSlipRecord quality_qcsliprecord
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=True blank=True unique=False indexed=True default=False target=companies.Company on_delete=CASCADE
  order_id CharField null=False blank=False unique=False indexed=True default=False
  batch_no CharField null=False blank=True unique=False indexed=True default=True
  product_type CharField null=False blank=True unique=False indexed=True default=True
  slip_kind CharField null=False blank=False unique=False indexed=True default=False
  sub_kind CharField null=False blank=True unique=False indexed=True default=True
  status CharField null=False blank=False unique=False indexed=True default=True choices=[('PENDING', 'Pending'), ('SAVED', 'Saved'), ('COMPLETED', 'Completed')]
  data JSONField null=False blank=False unique=False indexed=False default=True
  completed_at DateTimeField null=True blank=True unique=False indexed=False default=False
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('company', 'order_id', 'product_type', 'slip_kind', 'sub_kind') name='unique_qc_slip_per_order_and_kind'> unique_together: ()
  indexes:
quality.FinishedGoodsPlacement quality_finishedgoodsplacement
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  stock OneToOneField null=False blank=False unique=True indexed=True default=False target=quality.FinishedGoodsStock on_delete=PROTECT
  bay CharField null=False blank=False unique=False indexed=False default=False
  constraints: unique_together: []
  indexes:
quality.FinishedGoodsAllocation quality_finishedgoodsallocation
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  stock ForeignKey null=False blank=False unique=False indexed=True default=False target=quality.FinishedGoodsStock on_delete=PROTECT
  sales_order_line ForeignKey null=False blank=False unique=False indexed=True default=False target=sales_orders.SalesOrderLine on_delete=PROTECT
  quantity DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  allocated_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  allocated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  request_id UUIDField null=False blank=False unique=True indexed=False default=False
  constraints: <CheckConstraint: condition=(AND: ('quantity__gt', 0)) name='fg_allocation_quantity_positive'> unique_together: ()
  indexes:
quotations.Quotation quotations_quotation
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  reference CharField null=False blank=False unique=False indexed=False default=False
  customer ForeignKey null=False blank=False unique=False indexed=True default=False target=customers.Customer on_delete=PROTECT
  quotation_date DateField null=False blank=False unique=False indexed=False default=False
  valid_until DateField null=True blank=True unique=False indexed=False default=False
  currency CharField null=False blank=False unique=False indexed=False default=False
  notes CharField null=False blank=True unique=False indexed=False default=False
  status CharField null=False blank=False unique=False indexed=False default=True choices=[('DRAFT', 'Draft')]
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  created_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('company', 'reference') name='unique_quotation_company_reference'> unique_together: ()
  indexes:
quotations.QuotationLine quotations_quotationline
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  quotation ForeignKey null=False blank=False unique=False indexed=True default=False target=quotations.Quotation on_delete=CASCADE
  line_number PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  product ForeignKey null=False blank=False unique=False indexed=True default=False target=products.Product on_delete=PROTECT
  quantity DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  unit_price DecimalField null=False blank=False unique=False indexed=False default=True precision=14,4
  description CharField null=False blank=True unique=False indexed=False default=False
  line_amount DecimalField null=False blank=False unique=False indexed=False default=True precision=16,2
  product_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  product_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  sales_uom_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  sales_uom_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('quotation', 'line_number') name='unique_quotation_line_number'> <CheckConstraint: condition=(AND: ('quantity__gt', 0)) name='quotation_line_quantity_positive'> <CheckConstraint: condition=(AND: ('unit_price__gte', 0)) name='quotation_line_unit_price_nonnegative'> unique_together: ()
  indexes:
receiving.ContainerType receiving_containertype
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  code CharField null=False blank=False unique=True indexed=False default=False
  name CharField null=False blank=False unique=False indexed=False default=False
  description CharField null=False blank=True unique=False indexed=False default=False
  is_active BooleanField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
receiving.GoodsReceipt receiving_goodsreceipt
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  reference CharField null=False blank=False unique=True indexed=False default=False
  idempotency_key CharField null=False blank=True unique=False indexed=False default=False
  store ForeignKey null=False blank=False unique=False indexed=True default=False target=stores.SharedStore on_delete=PROTECT
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  source_purchase_order ForeignKey null=True blank=True unique=False indexed=True default=False target=purchasing.PurchaseOrder on_delete=PROTECT
  supplier_name CharField null=False blank=True unique=False indexed=False default=False
  status CharField null=False blank=False unique=False indexed=False default=True choices=[('DRAFT', 'Draft'), ('POSTED', 'Posted'), ('CANCELLED', 'Cancelled')]
  arrived_at DateTimeField null=False blank=False unique=False indexed=False default=False
  supplier_invoice_reference CharField null=False blank=True unique=False indexed=False default=False
  delivery_note_reference CharField null=False blank=True unique=False indexed=False default=False
  notes CharField null=False blank=True unique=False indexed=False default=False
  created_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  posted_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  posted_at DateTimeField null=True blank=True unique=False indexed=False default=False
  cancelled_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  cancelled_at DateTimeField null=True blank=True unique=False indexed=False default=False
  cancellation_reason CharField null=False blank=True unique=False indexed=False default=False
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  constraints: <UniqueConstraint: fields=('idempotency_key',) name='unique_nonblank_goods_receipt_idempotency_key' condition=(NOT (AND: ('idempotency_key', '')))> unique_together: ()
  indexes:
receiving.GoodsReceiptLine receiving_goodsreceiptline
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  goods_receipt ForeignKey null=False blank=False unique=False indexed=True default=False target=receiving.GoodsReceipt on_delete=CASCADE
  line_number PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  source_po_line ForeignKey null=True blank=True unique=False indexed=True default=False target=purchasing.PurchaseOrderIssueLineSnapshot on_delete=PROTECT
  material ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.Material on_delete=PROTECT
  unit ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.UnitOfMeasure on_delete=PROTECT
  received_quantity DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  lot_reference CharField null=False blank=True unique=False indexed=False default=False
  container_type ForeignKey null=True blank=True unique=False indexed=True default=False target=receiving.ContainerType on_delete=PROTECT
  container_quantity PositiveIntegerField null=True blank=True unique=False indexed=False default=False
  material_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  material_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_price DecimalField null=True blank=True unique=False indexed=False default=False precision=14,4
  currency_code CharField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('goods_receipt', 'line_number') name='unique_goods_receipt_line_number'> <CheckConstraint: condition=(AND: ('received_quantity__gt', 0)) name='goods_receipt_line_quantity_positive'> <CheckConstraint: condition=(OR: (AND: ('currency_code', ''), ('source_po_line__isnull', False), ('unit_price__isnull', True)), ('source_po_line__isnull', True)) name='goods_receipt_line_po_price_not_independently_set'> unique_together: ()
  indexes:
sales_orders.SalesOrder sales_orders_salesorder
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  reference CharField null=False blank=False unique=False indexed=False default=False
  customer ForeignKey null=False blank=False unique=False indexed=True default=False target=customers.Customer on_delete=PROTECT
  order_date DateField null=False blank=False unique=False indexed=False default=False
  requested_delivery_date DateField null=True blank=True unique=False indexed=False default=False
  planned_manufacturing_date DateField null=True blank=True unique=False indexed=False default=False
  customer_order_reference CharField null=False blank=True unique=False indexed=False default=False
  currency CharField null=False blank=False unique=False indexed=False default=False
  notes CharField null=False blank=True unique=False indexed=False default=False
  status CharField null=False blank=False unique=False indexed=False default=True choices=[('DRAFT', 'Draft'), ('CONFIRMED', 'Confirmed')]
  workflow_stage CharField null=False blank=True unique=False indexed=False default=True
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  created_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  confirmed_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  confirmed_at DateTimeField null=True blank=True unique=False indexed=False default=False
  confirmation_policy_version PositiveIntegerField null=True blank=True unique=False indexed=False default=False
  confirmation_policy_snapshot JSONField null=True blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('company', 'reference') name='unique_sales_order_company_reference'> unique_together: ()
  indexes:
sales_orders.SalesOrderLine sales_orders_salesorderline
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  sales_order ForeignKey null=False blank=False unique=False indexed=True default=False target=sales_orders.SalesOrder on_delete=CASCADE
  line_number PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  product ForeignKey null=False blank=False unique=False indexed=True default=False target=products.Product on_delete=PROTECT
  quantity DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  unit_price DecimalField null=False blank=False unique=False indexed=False default=True precision=14,4
  description CharField null=False blank=True unique=False indexed=False default=False
  line_amount DecimalField null=False blank=False unique=False indexed=False default=True precision=16,2
  product_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  product_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  product_type_snapshot CharField null=False blank=True unique=False indexed=False default=True
  sales_uom_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  sales_uom_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('sales_order', 'line_number') name='unique_sales_order_line_number'> <CheckConstraint: condition=(AND: ('quantity__gt', 0)) name='sales_order_line_quantity_positive'> <CheckConstraint: condition=(AND: ('unit_price__gte', 0)) name='sales_order_line_unit_price_nonnegative'> unique_together: ()
  indexes:
sales_orders.SalesOrderConfirmationPolicy sales_orders_salesorderconfirmationpolicy
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company OneToOneField null=False blank=False unique=True indexed=True default=False target=companies.Company on_delete=PROTECT
  allow_self_confirmation BooleanField null=True blank=True unique=False indexed=False default=False
  allow_zero_price_lines BooleanField null=True blank=True unique=False indexed=False default=False
  allow_past_requested_delivery_dates BooleanField null=True blank=True unique=False indexed=False default=False
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  created_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: []
  indexes:
stock_movements.StockMovement stock_movements_stockmovement
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  movement_type CharField null=False blank=False unique=False indexed=False default=False choices=[('RECEIPT_IN', 'Receipt in')]
  source_goods_receipt ForeignKey null=False blank=False unique=False indexed=True default=False target=receiving.GoodsReceipt on_delete=PROTECT
  source_receipt_line OneToOneField null=False blank=False unique=True indexed=True default=False target=receiving.GoodsReceiptLine on_delete=PROTECT
  store ForeignKey null=False blank=False unique=False indexed=True default=False target=stores.SharedStore on_delete=PROTECT
  source_company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  material ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.Material on_delete=PROTECT
  unit ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.UnitOfMeasure on_delete=PROTECT
  quantity DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  material_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  material_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  lot_reference CharField null=False blank=True unique=False indexed=False default=False
  posted_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  posted_at DateTimeField null=False blank=False unique=False indexed=False default=False
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <CheckConstraint: condition=(AND: ('quantity__gt', 0)) name='stock_movement_quantity_positive'> unique_together: ()
  indexes: <Index: fields=['store', 'source_company', 'material', 'posted_at'] name='sm_store_comp_mat_post_idx'>
stock_movements.LotQualityStatus stock_movements_lotqualitystatus
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  stock_movement OneToOneField null=False blank=False unique=True indexed=True default=False target=stock_movements.StockMovement on_delete=CASCADE
  status CharField null=False blank=False unique=False indexed=False default=True choices=[('APPROVED', 'Approved / Released'), ('UNDER_TEST', 'Under Test / Quarantine'), ('ON_HOLD', 'On Hold'), ('REJECTED', 'Rejected')]
  ar_no CharField null=False blank=True unique=False indexed=False default=False
  chemist CharField null=False blank=True unique=False indexed=False default=False
  remarks CharField null=False blank=True unique=False indexed=False default=False
  decided_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  decided_at DateTimeField null=False blank=False unique=False indexed=False default=False
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
stock_movements.AnalyticalReportSequence stock_movements_analyticalreportsequence
  code CharField null=False blank=False unique=True indexed=False default=False
  last_number PositiveBigIntegerField null=False blank=False unique=False indexed=False default=True
  constraints: unique_together: []
  indexes:
stock_movements.MaterialIssue stock_movements_materialissue
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  reference CharField null=False blank=False unique=True indexed=False default=False
  idempotency_key CharField null=False blank=True unique=False indexed=False default=False
  store ForeignKey null=False blank=False unique=False indexed=True default=False target=stores.SharedStore on_delete=PROTECT
  source_company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  material ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.Material on_delete=PROTECT
  unit ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.UnitOfMeasure on_delete=PROTECT
  issued_quantity DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  issued_at DateTimeField null=False blank=False unique=False indexed=False default=False
  batch_reference CharField null=False blank=True unique=False indexed=False default=False
  product_reference CharField null=False blank=True unique=False indexed=False default=False
  remarks CharField null=False blank=True unique=False indexed=False default=False
  status CharField null=False blank=False unique=False indexed=False default=True choices=[('DRAFT', 'Draft'), ('POSTED', 'Posted'), ('CANCELLED', 'Cancelled')]
  batch_plan ForeignKey null=True blank=True unique=False indexed=True default=False target=batch_plans.BatchPlan on_delete=PROTECT
  sales_order ForeignKey null=True blank=True unique=False indexed=True default=False target=sales_orders.SalesOrder on_delete=PROTECT
  material_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  material_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  created_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  posted_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  posted_at DateTimeField null=True blank=True unique=False indexed=False default=False
  cancelled_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  cancelled_at DateTimeField null=True blank=True unique=False indexed=False default=False
  cancellation_reason CharField null=False blank=True unique=False indexed=False default=False
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  constraints: <UniqueConstraint: fields=('idempotency_key',) name='unique_nonblank_material_issue_idempotency_key' condition=(NOT (AND: ('idempotency_key', '')))> <CheckConstraint: condition=(AND: ('issued_quantity__gt', 0)) name='material_issue_quantity_positive'> unique_together: ()
  indexes:
stock_movements.MaterialIssueLine stock_movements_materialissueline
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  material_issue ForeignKey null=False blank=False unique=False indexed=True default=False target=stock_movements.MaterialIssue on_delete=CASCADE
  line_number PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  material ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.Material on_delete=PROTECT
  unit ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.UnitOfMeasure on_delete=PROTECT
  issued_quantity DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  material_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  material_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('material_issue', 'line_number') name='unique_material_issue_line_number'> <CheckConstraint: condition=(AND: ('issued_quantity__gt', 0)) name='material_issue_line_quantity_positive'> unique_together: ()
  indexes:
stock_movements.MaterialIssueMovement stock_movements_materialissuemovement
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  source_material_issue ForeignKey null=False blank=False unique=False indexed=True default=False target=stock_movements.MaterialIssue on_delete=PROTECT
  source_line ForeignKey null=True blank=True unique=False indexed=True default=False target=stock_movements.MaterialIssueLine on_delete=PROTECT
  store ForeignKey null=False blank=False unique=False indexed=True default=False target=stores.SharedStore on_delete=PROTECT
  source_company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  material ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.Material on_delete=PROTECT
  unit ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.UnitOfMeasure on_delete=PROTECT
  quantity DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  material_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  material_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  unit_name_snapshot CharField null=False blank=True unique=False indexed=False default=False
  batch_reference CharField null=False blank=True unique=False indexed=False default=False
  product_reference CharField null=False blank=True unique=False indexed=False default=False
  remarks CharField null=False blank=True unique=False indexed=False default=False
  posted_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  posted_at DateTimeField null=False blank=False unique=False indexed=False default=False
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <CheckConstraint: condition=(AND: ('quantity__gt', 0)) name='material_issue_movement_quantity_positive'> unique_together: ()
  indexes: <Index: fields=['store', 'source_company', 'material', 'posted_at'] name='mim_store_comp_mat_post_idx'>
stock_movements.ProductionCustody stock_movements_productioncustody
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  source_issue ForeignKey null=False blank=False unique=False indexed=True default=False target=stock_movements.MaterialIssue on_delete=PROTECT
  source_line ForeignKey null=True blank=True unique=False indexed=True default=False target=stock_movements.MaterialIssueLine on_delete=PROTECT
  store ForeignKey null=False blank=False unique=False indexed=True default=False target=stores.SharedStore on_delete=PROTECT
  source_company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  material ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.Material on_delete=PROTECT
  unit ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.UnitOfMeasure on_delete=PROTECT
  batch_reference CharField null=False blank=True unique=False indexed=False default=False
  product_reference CharField null=False blank=True unique=False indexed=False default=False
  issued_quantity DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  consumed_quantity DecimalField null=False blank=False unique=False indexed=False default=True precision=14,3
  returned_quantity DecimalField null=False blank=False unique=False indexed=False default=True precision=14,3
  damaged_quantity DecimalField null=False blank=False unique=False indexed=False default=True precision=14,3
  disposed_quantity DecimalField null=False blank=False unique=False indexed=False default=True precision=14,3
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <CheckConstraint: condition=(AND: ('issued_quantity__gte', 0)) name='custody_issued_non_negative'> <CheckConstraint: condition=(AND: ('consumed_quantity__gte', 0)) name='custody_consumed_non_negative'> <CheckConstraint: condition=(AND: ('returned_quantity__gte', 0)) name='custody_returned_non_negative'> <CheckConstraint: condition=(AND: ('damaged_quantity__gte', 0)) name='custody_damaged_non_negative'> <CheckConstraint: condition=(AND: ('disposed_quantity__gte', 0)) name='custody_disposed_non_negative'> unique_together: ()
  indexes:
stock_movements.ProductionFloorEvent stock_movements_productionfloorevent
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  custody ForeignKey null=False blank=False unique=False indexed=True default=False target=stock_movements.ProductionCustody on_delete=PROTECT
  event_type CharField null=False blank=False unique=False indexed=False default=False choices=[('CONSUMPTION', 'Actual Consumption'), ('RETURN_UNUSED', 'Return Unused'), ('RETURN_DEFECTIVE', 'Return Defective'), ('DEFECT_CLASSIFIED', 'Defect Classification'), ('DISPOSAL', 'Disposal Under Policy')]
  quantity DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  reason CharField null=False blank=True unique=False indexed=False default=False
  disposal_policy CharField null=False blank=True unique=False indexed=False default=False
  notes TextField null=False blank=True unique=False indexed=False default=False
  recorded_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
stock_movements.MaterialReturn stock_movements_materialreturn
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  source_custody ForeignKey null=False blank=False unique=False indexed=True default=False target=stock_movements.ProductionCustody on_delete=PROTECT
  source_issue ForeignKey null=False blank=False unique=False indexed=True default=False target=stock_movements.MaterialIssue on_delete=PROTECT
  store ForeignKey null=False blank=False unique=False indexed=True default=False target=stores.SharedStore on_delete=PROTECT
  source_company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  material ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.Material on_delete=PROTECT
  unit ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.UnitOfMeasure on_delete=PROTECT
  return_type CharField null=False blank=False unique=False indexed=False default=False choices=[('UNUSED', 'Unused Return'), ('DEFECTIVE', 'Defective Return')]
  quantity DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  disposition CharField null=False blank=False unique=False indexed=False default=True choices=[('HELD_UNASSESSED', 'Held / Unassessed'), ('RELEASED_USABLE', 'Released to Usable'), ('QUARANTINE_REJECTED', 'Quarantine / Rejected')]
  batch_reference CharField null=False blank=True unique=False indexed=False default=False
  reason CharField null=False blank=True unique=False indexed=False default=False
  recorded_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  disposition_decided_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  disposition_decided_at DateTimeField null=True blank=True unique=False indexed=False default=False
  disposition_reason CharField null=False blank=True unique=False indexed=False default=False
  constraints: <CheckConstraint: condition=(AND: ('quantity__gt', 0)) name='material_return_quantity_positive'> unique_together: ()
  indexes: <Index: fields=['store', 'source_company', 'material', 'created_at'] name='mr_store_comp_mat_created_idx'>
stock_movements.PhysicalCountDraft stock_movements_physicalcountdraft
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  store ForeignKey null=False blank=False unique=False indexed=True default=False target=stores.SharedStore on_delete=PROTECT
  material ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.Material on_delete=PROTECT
  unit ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.UnitOfMeasure on_delete=PROTECT
  scope CharField null=False blank=False unique=False indexed=False default=True
  cutoff_date DateTimeField null=False blank=False unique=False indexed=False default=True
  book_reference_quantity DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  actual_count_quantity DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  discrepancy_quantity DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  reason CharField null=False blank=True unique=False indexed=False default=False
  recorded_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  recorded_at DateTimeField null=False blank=False unique=False indexed=False default=True
  status CharField null=False blank=False unique=False indexed=False default=True choices=[('DRAFT', 'Draft Count'), ('RECONCILED', 'Reconciled (Pending Policy)')]
  posting_blocker_reason CharField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
stock_movements.CutoverStockDraft stock_movements_cutoverstockdraft
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  store ForeignKey null=False blank=False unique=False indexed=True default=False target=stores.SharedStore on_delete=PROTECT
  material ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.Material on_delete=PROTECT
  unit ForeignKey null=False blank=False unique=False indexed=True default=False target=catalog.UnitOfMeasure on_delete=PROTECT
  effective_date DateField null=False blank=False unique=False indexed=False default=False
  quantity DecimalField null=False blank=False unique=False indexed=False default=False precision=14,3
  source_reference CharField null=False blank=False unique=False indexed=False default=False
  remarks TextField null=False blank=True unique=False indexed=False default=False
  recorded_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  status CharField null=False blank=False unique=False indexed=False default=True choices=[('DRAFT', 'Draft Opening Baseline'), ('SUPERSEDED', 'Superseded')]
  posting_blocker_reason CharField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <CheckConstraint: condition=(AND: ('quantity__gte', 0)) name='cutover_draft_quantity_non_negative'> unique_together: ()
  indexes:
store_preparation.StorePreparation store_preparation_storepreparation
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  batch_plan OneToOneField null=True blank=True unique=True indexed=True default=False target=batch_plans.BatchPlan on_delete=PROTECT
  sales_order_line ForeignKey null=True blank=True unique=False indexed=True default=False target=sales_orders.SalesOrderLine on_delete=PROTECT
  store ForeignKey null=False blank=False unique=False indexed=True default=False target=stores.SharedStore on_delete=PROTECT
  packing_type CharField null=False blank=True unique=False indexed=False default=False
  insert_required BooleanField null=True blank=True unique=False indexed=False default=False
  label_note CharField null=False blank=True unique=False indexed=False default=True
  box_note CharField null=False blank=True unique=False indexed=False default=True
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  created_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <CheckConstraint: condition=(OR: (AND: ('batch_plan__isnull', False), ('sales_order_line__isnull', True)), (AND: ('batch_plan__isnull', True), ('sales_order_line__isnull', False))) name='store_prep_exactly_one_owner'> <UniqueConstraint: fields=('store', 'sales_order_line') name='unique_line_store_preparation' condition=(AND: ('batch_plan__isnull', True))> unique_together: ()
  indexes:
bmr.BatchManufacturingRecord bmr_batchmanufacturingrecord
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  batch_plan OneToOneField null=False blank=False unique=True indexed=True default=False target=batch_plans.BatchPlan on_delete=PROTECT
  formula_revision ForeignKey null=False blank=False unique=False indexed=True default=False target=formulas.FormulaRevision on_delete=PROTECT
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  created_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
bmr.BMRLine bmr_bmrline
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  bmr ForeignKey null=False blank=False unique=False indexed=True default=False target=bmr.BatchManufacturingRecord on_delete=PROTECT
  slip CharField null=False blank=False unique=False indexed=False default=False choices=[('RAW', 'Raw material requisition slip'), ('PACKING', 'Packing material requirement slip')]
  line_number PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  formula_line_id PositiveIntegerField null=False blank=False unique=False indexed=False default=False
  material_code CharField null=False blank=False unique=False indexed=False default=False
  material_name CharField null=False blank=False unique=False indexed=False default=False
  unit_code CharField null=False blank=False unique=False indexed=False default=False
  required_text CharField null=False blank=False unique=False indexed=False default=False
  special_value CharField null=False blank=True unique=False indexed=False default=True
  label_claim CharField null=False blank=True unique=False indexed=False default=True
  ar_no CharField null=False blank=True unique=False indexed=False default=True
  qty_received CharField null=False blank=True unique=False indexed=False default=True
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  updated_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=PROTECT
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('bmr', 'slip', 'line_number') name='unique_bmr_slip_line'> unique_together: ()
  indexes:
bmr.BMRDocument bmr_bmrdocument
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=True blank=True unique=False indexed=True default=False target=companies.Company on_delete=CASCADE
  order_id CharField null=False blank=False unique=False indexed=True default=False
  batch_no CharField null=False blank=True unique=False indexed=True default=True
  bmr_type CharField null=False blank=False unique=False indexed=False default=True
  data JSONField null=False blank=False unique=False indexed=False default=True
  is_draft BooleanField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
bmr.ProductionOrderStatus bmr_productionorderstatus
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=True blank=True unique=False indexed=True default=False target=companies.Company on_delete=CASCADE
  order_id CharField null=False blank=False unique=False indexed=True default=False
  order_reference CharField null=False blank=True unique=False indexed=True default=False
  batch_no CharField null=False blank=True unique=False indexed=False default=True
  bmr_status CharField null=False blank=False unique=False indexed=False default=True choices=[('YES', 'Yes'), ('NO', 'No')]
  production_status CharField null=False blank=False unique=False indexed=False default=True
  production_remark TextField null=False blank=True unique=False indexed=False default=True
  packaging_status CharField null=False blank=False unique=False indexed=False default=True
  dispatch_status CharField null=False blank=False unique=False indexed=False default=True choices=[('YES', 'Yes'), ('NO', 'No')]
  in_records BooleanField null=False blank=False unique=False indexed=True default=True
  sent_to_records_at DateTimeField null=True blank=True unique=False indexed=True default=False
  sent_to_records_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=SET_NULL
  is_dispatch_confirmed BooleanField null=False blank=False unique=False indexed=True default=True
  qa_status CharField null=False blank=True unique=False indexed=False default=True
  qa_remark TextField null=False blank=True unique=False indexed=False default=True
  dispatched_at DateTimeField null=True blank=True unique=False indexed=False default=False
  dispatched_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=SET_NULL
  is_locked BooleanField null=False blank=False unique=False indexed=True default=True
  physically_dispatched BooleanField null=False blank=False unique=False indexed=False default=True
  coa_returned BooleanField null=False blank=False unique=False indexed=True default=True
  coa_returned_at DateTimeField null=True blank=True unique=False indexed=False default=False
  coa_returned_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=SET_NULL
  coa_return_reason TextField null=False blank=True unique=False indexed=False default=True
  production_returned BooleanField null=False blank=False unique=False indexed=True default=True
  production_returned_at DateTimeField null=True blank=True unique=False indexed=False default=False
  production_returned_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=SET_NULL
  production_return_reason TextField null=False blank=True unique=False indexed=False default=True
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: (('company', 'order_id'),)
  indexes:
bmr.BMRDocumentAttachment bmr_bmrdocumentattachment
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=PROTECT
  batch_plan ForeignKey null=False blank=False unique=False indexed=True default=False target=batch_plans.BatchPlan on_delete=PROTECT
  batch_number CharField null=False blank=False unique=False indexed=True default=False
  product_name_snapshot CharField null=False blank=False unique=False indexed=False default=False
  product_code_snapshot CharField null=False blank=True unique=False indexed=False default=False
  bmr_number CharField null=False blank=True unique=False indexed=False default=False
  document_name CharField null=False blank=False unique=False indexed=False default=False
  document_type CharField null=False blank=False unique=False indexed=False default=True choices=[('MASTER_BMR', 'Master BMR'), ('RAW_MATERIAL_SLIP', 'Raw Material Issue Slip'), ('WEIGHING_SLIP', 'Weighing Slip'), ('MANUFACTURING_RECORD', 'Manufacturing Record'), ('IN_PROCESS_QC', 'In-Process QC Record'), ('PACKAGING_RECORD', 'Packaging Record'), ('RECONCILIATION', 'Yield & Reconciliation Record'), ('FINAL_APPROVAL', 'Final BMR Approval'), ('OTHER', 'Other BMR Attachment')]
  file FileField null=False blank=False unique=False indexed=False default=False
  file_size PositiveBigIntegerField null=False blank=False unique=False indexed=False default=True
  mime_type CharField null=False blank=True unique=False indexed=False default=False
  sha256_checksum CharField null=False blank=True unique=False indexed=True default=False
  version PositiveIntegerField null=False blank=False unique=False indexed=False default=True
  status CharField null=False blank=False unique=False indexed=False default=True choices=[('ATTACHED', 'Attached'), ('ARCHIVED', 'Archived')]
  remarks TextField null=False blank=True unique=False indexed=False default=True
  uploaded_by ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=PROTECT
  uploaded_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
bmr.OrderDocumentRecord bmr_orderdocumentrecord
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=True blank=True unique=False indexed=True default=False target=companies.Company on_delete=CASCADE
  order_id CharField null=False blank=False unique=False indexed=True default=False
  order_reference CharField null=False blank=True unique=False indexed=True default=True
  product_type CharField null=False blank=True unique=False indexed=True default=True
  batch_no CharField null=False blank=True unique=False indexed=True default=True
  doc_type CharField null=False blank=False unique=False indexed=True default=False choices=[('ATTACHMENT_1', 'Attachment 1 (RM Requisition Slip)'), ('ATTACHMENT_2', 'Attachment 2 (Test Request / Receipt)'), ('ATTACHMENT_3', 'Attachment 3 (Bulk Release Slip)'), ('ATTACHMENT_4', 'Attachment 4 (PM Requisition Slip)'), ('ATTACHMENT_5', 'Attachment 5 (After Test / FP)'), ('ATTACHMENT_6', 'Attachment 6 (Transfer Slip)'), ('BMR', 'Batch Manufacturing Record'), ('COA', 'Certificate of Analysis'), ('INVOICE', 'Invoice')]
  sub_type CharField null=False blank=True unique=False indexed=True default=True
  title CharField null=False blank=True unique=False indexed=False default=True
  status CharField null=False blank=False unique=False indexed=True default=True choices=[('PENDING', 'Pending'), ('SAVED', 'Saved'), ('COMPLETED', 'Completed')]
  data JSONField null=False blank=False unique=False indexed=False default=True
  file FileField null=True blank=True unique=False indexed=False default=False
  is_locked BooleanField null=False blank=False unique=False indexed=True default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('company', 'order_id', 'doc_type', 'sub_type') name='unique_order_doc_type_sub_type'> unique_together: ()
  indexes:
bmr.OrderDispatchAuditLog bmr_orderdispatchauditlog
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=True blank=True unique=False indexed=True default=False target=companies.Company on_delete=CASCADE
  order_id CharField null=False blank=False unique=False indexed=True default=False
  order_reference CharField null=False blank=True unique=False indexed=True default=True
  action CharField null=False blank=False unique=False indexed=True default=False choices=[('DISPATCH', 'Dispatched to Records & Dispatch'), ('SEND_TO_RECORDS', 'Sent to Records'), ('DISPATCH_CONFIRM', 'Dispatch Confirmed'), ('RETURN_TO_PRODUCTION', 'Returned to Production'), ('BACK_TO_COA', 'Sent Back to COA')]
  actor ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=SET_NULL
  actor_username CharField null=False blank=True unique=False indexed=False default=True
  reason TextField null=False blank=True unique=False indexed=False default=True
  metadata JSONField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
bmr.DispatchRecord bmr_dispatchrecord
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=True blank=True unique=False indexed=True default=False target=companies.Company on_delete=CASCADE
  order_id CharField null=False blank=False unique=False indexed=True default=False
  order_reference CharField null=False blank=True unique=False indexed=True default=True
  product_name CharField null=False blank=True unique=False indexed=False default=True
  product_type CharField null=False blank=True unique=False indexed=False default=True
  batch_no CharField null=False blank=True unique=False indexed=False default=True
  order_date DateField null=True blank=True unique=False indexed=False default=False
  dispatched_at DateTimeField null=False blank=True unique=False indexed=True default=False
  dispatched_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=SET_NULL
  dispatched_by_username CharField null=False blank=True unique=False indexed=False default=True
  notes TextField null=False blank=True unique=False indexed=False default=True
  constraints: unique_together: ()
  indexes:
suppliers.Supplier suppliers_supplier
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  code CharField null=False blank=False unique=True indexed=False default=False
  legal_name CharField null=False blank=False unique=False indexed=False default=False
  display_name CharField null=False blank=True unique=False indexed=False default=False
  contact_name CharField null=False blank=True unique=False indexed=False default=False
  email CharField null=False blank=True unique=False indexed=False default=False
  phone CharField null=False blank=True unique=False indexed=False default=False
  address_line_1 CharField null=False blank=True unique=False indexed=False default=False
  address_line_2 CharField null=False blank=True unique=False indexed=False default=False
  city CharField null=False blank=True unique=False indexed=False default=False
  state_region CharField null=False blank=True unique=False indexed=False default=False
  postal_code CharField null=False blank=True unique=False indexed=False default=False
  country_code CharField null=False blank=True unique=False indexed=False default=False
  is_active BooleanField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
users.User users_user
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  password CharField null=False blank=False unique=False indexed=False default=False
  last_login DateTimeField null=True blank=True unique=False indexed=False default=False
  is_superuser BooleanField null=False blank=False unique=False indexed=False default=True
  username CharField null=False blank=False unique=True indexed=False default=False
  first_name CharField null=False blank=True unique=False indexed=False default=False
  last_name CharField null=False blank=True unique=False indexed=False default=False
  is_staff BooleanField null=False blank=False unique=False indexed=False default=True
  is_active BooleanField null=False blank=False unique=False indexed=False default=True
  date_joined DateTimeField null=False blank=False unique=False indexed=False default=True
  email CharField null=False blank=False unique=True indexed=False default=False
  phone CharField null=False blank=True unique=False indexed=False default=True
  employee_id CharField null=False blank=True unique=False indexed=False default=True
  department CharField null=False blank=True unique=False indexed=False default=True
  designation CharField null=False blank=True unique=False indexed=False default=True
  joining_date DateField null=True blank=True unique=False indexed=False default=False
  employment_status CharField null=False blank=False unique=False indexed=False default=True choices=[('active', 'Active'), ('probation', 'Probation'), ('notice', 'Notice period'), ('resigned', 'Resigned'), ('terminated', 'Terminated')]
  shift CharField null=False blank=True unique=False indexed=False default=True
  common_inventory_access BooleanField null=False blank=False unique=False indexed=False default=True
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
hrms.Department hrms_department
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=True blank=True unique=False indexed=True default=False target=companies.Company on_delete=CASCADE
  name CharField null=False blank=False unique=False indexed=False default=False
  code CharField null=False blank=True unique=False indexed=False default=False
  description TextField null=False blank=True unique=False indexed=False default=False
  is_active BooleanField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
hrms.Designation hrms_designation
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=True blank=True unique=False indexed=True default=False target=companies.Company on_delete=CASCADE
  department ForeignKey null=True blank=True unique=False indexed=True default=False target=hrms.Department on_delete=SET_NULL
  name CharField null=False blank=False unique=False indexed=False default=False
  code CharField null=False blank=True unique=False indexed=False default=False
  level CharField null=False blank=True unique=False indexed=False default=False
  description TextField null=False blank=True unique=False indexed=False default=False
  is_active BooleanField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
hrms.Shift hrms_shift
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=True blank=True unique=False indexed=True default=False target=companies.Company on_delete=CASCADE
  name CharField null=False blank=False unique=False indexed=False default=False
  code CharField null=False blank=True unique=False indexed=False default=False
  start_time TimeField null=False blank=False unique=False indexed=False default=False
  end_time TimeField null=False blank=False unique=False indexed=False default=False
  grace_period_mins IntegerField null=False blank=False unique=False indexed=False default=True
  half_day_hours DecimalField null=False blank=False unique=False indexed=False default=True precision=4,2
  full_day_hours DecimalField null=False blank=False unique=False indexed=False default=True precision=4,2
  working_days JSONField null=False blank=True unique=False indexed=False default=True
  is_active BooleanField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
hrms.Holiday hrms_holiday
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=True blank=True unique=False indexed=True default=False target=companies.Company on_delete=CASCADE
  name CharField null=False blank=False unique=False indexed=False default=False
  date DateField null=False blank=False unique=False indexed=False default=False
  description TextField null=False blank=True unique=False indexed=False default=False
  is_optional BooleanField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
hrms.LeaveType hrms_leavetype
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=True blank=True unique=False indexed=True default=False target=companies.Company on_delete=CASCADE
  name CharField null=False blank=False unique=False indexed=False default=False
  code CharField null=False blank=False unique=False indexed=False default=False
  days_allowed DecimalField null=False blank=False unique=False indexed=False default=True precision=5,1
  is_paid BooleanField null=False blank=False unique=False indexed=False default=True
  is_carry_forward BooleanField null=False blank=False unique=False indexed=False default=True
  description TextField null=False blank=True unique=False indexed=False default=False
  is_active BooleanField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
hrms.EmployeeProfile hrms_employeeprofile
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  user OneToOneField null=False blank=False unique=True indexed=True default=False target=users.User on_delete=CASCADE
  gender CharField null=False blank=True unique=False indexed=False default=True
  dob DateField null=True blank=True unique=False indexed=False default=False
  employment_type CharField null=False blank=True unique=False indexed=False default=True
  reporting_manager ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=SET_NULL
  shift ForeignKey null=True blank=True unique=False indexed=True default=False target=hrms.Shift on_delete=SET_NULL
  department ForeignKey null=True blank=True unique=False indexed=True default=False target=hrms.Department on_delete=SET_NULL
  designation ForeignKey null=True blank=True unique=False indexed=True default=False target=hrms.Designation on_delete=SET_NULL
  emergency_contact_name CharField null=False blank=True unique=False indexed=False default=False
  emergency_contact_relation CharField null=False blank=True unique=False indexed=False default=False
  emergency_contact_phone CharField null=False blank=True unique=False indexed=False default=False
  bank_name CharField null=False blank=True unique=False indexed=False default=False
  bank_account_number CharField null=False blank=True unique=False indexed=False default=False
  bank_ifsc CharField null=False blank=True unique=False indexed=False default=False
  monthly_salary DecimalField null=True blank=True unique=False indexed=False default=False precision=12,2
  pan CharField null=False blank=True unique=False indexed=False default=False
  uan CharField null=False blank=True unique=False indexed=False default=False
  aadhaar CharField null=False blank=True unique=False indexed=False default=False
  photo_url TextField null=False blank=True unique=False indexed=False default=False
  documents JSONField null=False blank=True unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: []
  indexes:
hrms.AttendanceRecord hrms_attendancerecord
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=CASCADE
  user ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=CASCADE
  date DateField null=False blank=False unique=False indexed=False default=False
  check_in DateTimeField null=True blank=True unique=False indexed=False default=False
  check_out DateTimeField null=True blank=True unique=False indexed=False default=False
  status CharField null=False blank=False unique=False indexed=False default=True choices=[('PRESENT', 'Present'), ('ABSENT', 'Absent'), ('HALF_DAY', 'Half Day'), ('LATE', 'Late'), ('EARLY_EXIT', 'Early Exit'), ('LEAVE', 'On Leave'), ('HOLIDAY', 'Holiday'), ('WEEKLY_OFF', 'Weekly Off'), ('WFH', 'Work From Home')]
  working_hours DecimalField null=False blank=False unique=False indexed=False default=True precision=5,2
  shift ForeignKey null=True blank=True unique=False indexed=True default=False target=hrms.Shift on_delete=SET_NULL
  notes TextField null=False blank=True unique=False indexed=False default=False
  is_manual BooleanField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('user', 'date') name='unique_user_attendance_date'> unique_together: ()
  indexes:
hrms.AttendanceRegularization hrms_attendanceregularization
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=CASCADE
  user ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=CASCADE
  date DateField null=False blank=False unique=False indexed=False default=False
  check_in TimeField null=True blank=True unique=False indexed=False default=False
  check_out TimeField null=True blank=True unique=False indexed=False default=False
  reason TextField null=False blank=False unique=False indexed=False default=False
  status CharField null=False blank=False unique=False indexed=False default=True choices=[('PENDING', 'Pending'), ('APPROVED', 'Approved'), ('REJECTED', 'Rejected')]
  actioned_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=SET_NULL
  actioned_at DateTimeField null=True blank=True unique=False indexed=False default=False
  rejection_reason TextField null=False blank=True unique=False indexed=False default=False
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
hrms.LeaveRequest hrms_leaverequest
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=CASCADE
  user ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=CASCADE
  leave_type ForeignKey null=True blank=True unique=False indexed=True default=False target=hrms.LeaveType on_delete=PROTECT
  from_date DateField null=False blank=False unique=False indexed=False default=False
  to_date DateField null=False blank=False unique=False indexed=False default=False
  days DecimalField null=False blank=False unique=False indexed=False default=True precision=5,1
  reason TextField null=False blank=False unique=False indexed=False default=False
  status CharField null=False blank=False unique=False indexed=False default=True choices=[('PENDING', 'Pending'), ('APPROVED', 'Approved'), ('REJECTED', 'Rejected'), ('CANCELLED', 'Cancelled')]
  actioned_by ForeignKey null=True blank=True unique=False indexed=True default=False target=users.User on_delete=SET_NULL
  actioned_at DateTimeField null=True blank=True unique=False indexed=False default=False
  rejection_reason TextField null=False blank=True unique=False indexed=False default=False
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
hrms.SalaryStructure hrms_salarystructure
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=CASCADE
  user ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=CASCADE
  effective_from DateField null=False blank=False unique=False indexed=False default=True
  basic DecimalField null=False blank=False unique=False indexed=False default=True precision=12,2
  allowances DecimalField null=False blank=False unique=False indexed=False default=True precision=12,2
  incentives DecimalField null=False blank=False unique=False indexed=False default=True precision=12,2
  bonus DecimalField null=False blank=False unique=False indexed=False default=True precision=12,2
  other DecimalField null=False blank=False unique=False indexed=False default=True precision=12,2
  deductions DecimalField null=False blank=False unique=False indexed=False default=True precision=12,2
  pf_deduction DecimalField null=False blank=False unique=False indexed=False default=True precision=12,2
  esi_deduction DecimalField null=False blank=False unique=False indexed=False default=True precision=12,2
  tax_deduction DecimalField null=False blank=False unique=False indexed=False default=True precision=12,2
  net_salary DecimalField null=False blank=False unique=False indexed=False default=True precision=12,2
  note TextField null=False blank=True unique=False indexed=False default=False
  is_active BooleanField null=False blank=False unique=False indexed=False default=True
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: unique_together: ()
  indexes:
hrms.PayrollRecord hrms_payrollrecord
  id BigAutoField null=False blank=True unique=True indexed=False default=False
  company ForeignKey null=False blank=False unique=False indexed=True default=False target=companies.Company on_delete=CASCADE
  user ForeignKey null=False blank=False unique=False indexed=True default=False target=users.User on_delete=CASCADE
  month CharField null=False blank=False unique=False indexed=False default=False
  basic DecimalField null=False blank=False unique=False indexed=False default=True precision=12,2
  allowances DecimalField null=False blank=False unique=False indexed=False default=True precision=12,2
  deductions DecimalField null=False blank=False unique=False indexed=False default=True precision=12,2
  gross_salary DecimalField null=False blank=False unique=False indexed=False default=True precision=12,2
  net_salary DecimalField null=False blank=False unique=False indexed=False default=True precision=12,2
  present_days DecimalField null=False blank=False unique=False indexed=False default=True precision=5,1
  absent_days DecimalField null=False blank=False unique=False indexed=False default=True precision=5,1
  paid_leave_days DecimalField null=False blank=False unique=False indexed=False default=True precision=5,1
  unpaid_leave_days DecimalField null=False blank=False unique=False indexed=False default=True precision=5,1
  total_working_days DecimalField null=False blank=False unique=False indexed=False default=True precision=5,1
  status CharField null=False blank=False unique=False indexed=False default=True choices=[('DRAFT', 'Draft'), ('PROCESSED', 'Processed'), ('APPROVED', 'Approved'), ('PAID', 'Paid')]
  payment_date DateField null=True blank=True unique=False indexed=False default=False
  payment_mode CharField null=False blank=True unique=False indexed=False default=True
  reference_number CharField null=False blank=True unique=False indexed=False default=False
  notes TextField null=False blank=True unique=False indexed=False default=False
  created_at DateTimeField null=False blank=True unique=False indexed=False default=False
  updated_at DateTimeField null=False blank=True unique=False indexed=False default=False
  constraints: <UniqueConstraint: fields=('company', 'user', 'month') name='unique_company_user_payroll_month'> unique_together: ()
  indexes:
~~~
## UI entry points and source references
~~~text
frontend-junior/src/features/inventory/Inventory.jsx:268:            {activeSection === 'overview' && (
frontend-junior/src/features/inventory/Inventory.jsx:279:            {activeSection === 'products' && productFormulasMatch && (
frontend-junior/src/features/inventory/Inventory.jsx:286:            {activeSection === 'products' && !productFormulasMatch && (
frontend-junior/src/features/inventory/Inventory.jsx:290:            {activeSection === 'materials' && materialDetailMatch && (
frontend-junior/src/features/inventory/Inventory.jsx:300:            {activeSection === 'materials' && !materialDetailMatch && (
frontend-junior/src/features/inventory/Inventory.jsx:308:            {activeSection === 'orders' && (
frontend-junior/src/features/inventory/Inventory.jsx:315:            {activeSection === 'control-samples' && (
frontend-junior/src/features/inventory/Inventory.jsx:319:            {activeSection === 'stock' && (
frontend-junior/src/features/inventory/Inventory.jsx:329:            {activeSection === 'issue-return' && (
frontend-junior/src/features/inventory/Inventory.jsx:340:            {activeSection === 'batch-planning' && (
frontend-junior/src/features/inventory/Inventory.jsx:346:            {activeSection === 'suppliers' && (
frontend-junior/src/routes/AppRoutes.jsx:130:        path="/"
frontend-junior/src/routes/AppRoutes.jsx:151:          path="/login"
frontend-junior/src/routes/AppRoutes.jsx:173:          path="/workspace-select"
frontend-junior/src/routes/AppRoutes.jsx:195:            path="/profile"
frontend-junior/src/routes/AppRoutes.jsx:207:            path="/dashboard"
frontend-junior/src/routes/AppRoutes.jsx:221:            path="/companies"
frontend-junior/src/routes/AppRoutes.jsx:242:            path="/inventory/*"
frontend-junior/src/routes/AppRoutes.jsx:256:            path="/products"
frontend-junior/src/routes/AppRoutes.jsx:263:            path="/products/:companyId/:productId/formulas"
frontend-junior/src/routes/AppRoutes.jsx:270:            path="/operations"
frontend-junior/src/routes/AppRoutes.jsx:278:            path="/orders"
frontend-junior/src/routes/AppRoutes.jsx:284:            path="/quality"
frontend-junior/src/routes/AppRoutes.jsx:292:            path="/material-qc"
frontend-junior/src/routes/AppRoutes.jsx:300:            path="/qc"
frontend-junior/src/routes/AppRoutes.jsx:307:            path="/qc/view/:orderId"
frontend-junior/src/routes/AppRoutes.jsx:319:            path="/production"
frontend-junior/src/routes/AppRoutes.jsx:337:            path="/production/bmr"
frontend-junior/src/routes/AppRoutes.jsx:355:            path="/production/bmr/:orderId"
frontend-junior/src/routes/AppRoutes.jsx:374:            path="/records"
frontend-junior/src/routes/AppRoutes.jsx:393:            path="/bmr-records"
frontend-junior/src/routes/AppRoutes.jsx:399:            path="/dispatch"
frontend-junior/src/routes/AppRoutes.jsx:417:            path="/production/invoice/:orderId"
frontend-junior/src/routes/AppRoutes.jsx:435:            path="/invoices/new"
frontend-junior/src/routes/AppRoutes.jsx:453:            path="/invoices/view/:id"
frontend-junior/src/routes/AppRoutes.jsx:471:            path="/invoices/:id"
frontend-junior/src/routes/AppRoutes.jsx:489:            path="/invoices"
frontend-junior/src/routes/AppRoutes.jsx:501:            path="/customer-management"
frontend-junior/src/routes/AppRoutes.jsx:511:            path="/hrms"
frontend-junior/src/routes/AppRoutes.jsx:519:            path="/hrms/employees"
frontend-junior/src/routes/AppRoutes.jsx:536:            path="/hrms/attendance"
frontend-junior/src/routes/AppRoutes.jsx:544:            path="/hrms/leave"
frontend-junior/src/routes/AppRoutes.jsx:552:            path="/hrms/holidays"
frontend-junior/src/routes/AppRoutes.jsx:560:            path="/hrms/shifts"
frontend-junior/src/routes/AppRoutes.jsx:568:            path="/hrms/designations"
frontend-junior/src/routes/AppRoutes.jsx:584:            path="/hrms/designation"
frontend-junior/src/routes/AppRoutes.jsx:596:            path="/hrms/payroll"
frontend-junior/src/routes/AppRoutes.jsx:610:            path="/hrms/my-salary"
frontend-junior/src/routes/AppRoutes.jsx:626:            path="/hrms/salary-history"
frontend-junior/src/routes/AppRoutes.jsx:650:            path="/hrms/audit-log"
frontend-junior/src/routes/AppRoutes.jsx:671:            path="/hrms/reports"
frontend-junior/src/routes/AppRoutes.jsx:696:        path="*"
~~~
## Existing tests, fixtures and commands
~~~text
backend/apps/common/management/commands\seed_demo_data.py
backend/apps/common/management/commands\seed_demo_orders.py
backend/tests\test_auth.py
backend/tests\test_batch_manager_access.py
backend/tests\test_batch_number_allocation.py
backend/tests\test_batch_plans.py
backend/tests\test_batch_quality.py
backend/tests\test_batch_register.py
backend/tests\test_bmr.py
backend/tests\test_catalog.py
backend/tests\test_companies.py
backend/tests\test_company_management.py
backend/tests\test_container_types.py
backend/tests\test_customer_import.py
backend/tests\test_customers.py
backend/tests\test_department_workflow.py
backend/tests\test_dispatch_invoice.py
backend/tests\test_document_management.py
backend/tests\test_formula_approval.py
backend/tests\test_formula_imports.py
backend/tests\test_formula_requirement_preview.py
backend/tests\test_formulas.py
backend/tests\test_health.py
backend/tests\test_incoming_inspections.py
backend/tests\test_material_catalog_capability.py
backend/tests\test_material_imports.py
backend/tests\test_material_issues.py
backend/tests\test_material_reorder_setting.py
backend/tests\test_material_requisitions.py
backend/tests\test_material_specifications.py
backend/tests\test_order_line_preparation.py
backend/tests\test_organization_setup_capability.py
backend/tests\test_p0_dispatch_qc.py
backend/tests\test_permissions.py
backend/tests\test_phase1_scalability.py
backend/tests\test_phase1_security.py
backend/tests\test_product_imports.py
backend/tests\test_production_custody.py
backend/tests\test_products.py
backend/tests\test_purchase_orders.py
backend/tests\test_purchase_requests.py
backend/tests\test_quotations.py
backend/tests\test_receiving.py
backend/tests\test_requisition_status.py
backend/tests\test_role_management.py
backend/tests\test_sales_order_confirmation_preview.py
backend/tests\test_sales_order_confirmation.py
backend/tests\test_sales_order_delete.py
backend/tests\test_sales_orders.py
backend/tests\test_seed_demo_data.py
backend/tests\test_stock_movements.py
backend/tests\test_storage_locations.py
backend/tests\test_store_manager_access.py
backend/tests\test_store_permissions.py
backend/tests\test_store_preparation.py
backend/tests\test_store_purchasing.py
backend/tests\test_store_summary.py
backend/tests\test_stores.py
backend/tests\test_suppliers.py
backend/tests\test_user_management.py
backend/tests\test_users.py
frontend-junior/src\context\AuthProvider.test.jsx
frontend-junior/src\features\auth\authCapabilities.test.js
frontend-junior/src\features\auth\authService.test.js
frontend-junior/src\features\bmr\bmrService.test.js
frontend-junior/src\features\formulas\formulasService.test.js
frontend-junior/src\features\formulas\ProductBatchHistoryTab.test.jsx
frontend-junior/src\features\formulas\slips\syrupSlips.test.jsx
frontend-junior/src\features\inventory\components\PurchaseOrderModal.test.jsx
frontend-junior/src\features\inventory\purchasingService.test.js
frontend-junior/src\features\inventory\tabs\CommonMaterialsTab.test.jsx
frontend-junior/src\features\inventory\tabs\CommonOrdersTab.test.jsx
frontend-junior/src\features\inventory\tabs\ControlSampleRegisterTab.test.jsx
frontend-junior/src\features\inventory\tabs\IssueReturnTab.test.jsx
frontend-junior/src\features\inventory\tabs\MaterialRegisterPage.test.jsx
frontend-junior/src\features\inventory\tabs\OverviewTab.test.jsx
frontend-junior/src\features\inventory\tabs\ProductsPage.test.jsx
frontend-junior/src\features\inventory\tabs\StockLedgerTab.test.jsx
frontend-junior/src\features\inventory\tabs\StockTab.test.jsx
frontend-junior/src\features\inventory\tabs\SuppliersPage.test.jsx
frontend-junior/src\features\manufacturing\batchPlansService.test.js
frontend-junior/src\features\manufacturing\materialRequisitionsService.test.js
frontend-junior/src\features\operations\CustomerImportModal.test.jsx
frontend-junior/src\features\operations\SalesOrdersPanel.batchSequence.test.jsx
frontend-junior/src\features\operations\SalesOrdersPanel.delete.test.jsx
frontend-junior/src\features\operations\SalesOrdersPanel.productionPlanning.test.jsx
frontend-junior/src\features\operations\salesOrdersService.delete.test.js
frontend-junior/src\features\operations\storePreparationService.test.js
frontend-junior/src\features\organizationSetup\OrganizationSetupPage.test.jsx
frontend-junior/src\features\organizationSetup\organizationSetupService.test.js
frontend-junior/src\features\organizationSetup\RolePermissionEditor.test.jsx
frontend-junior/src\features\production\BmrForm.test.jsx
frontend-junior/src\features\products\productsService.test.js
frontend-junior/src\features\qc\QcList.test.jsx
frontend-junior/src\features\quality\documentsService.test.js
frontend-junior/src\features\quality\formulaQaStatus.test.js
frontend-junior/src\features\quality\materialQcSlips.test.jsx
frontend-junior/src\features\quality\qaDemoRecords.test.js
frontend-junior/src\features\quality\qcOrderListAndTabs.test.jsx
frontend-junior/src\features\quality\qcSlipService.test.js
frontend-junior/src\features\quality\qualityService.test.js
frontend-junior/src\features\records\RecordsPage.test.jsx
frontend-junior/src\features\records\SavedRecordDocument.test.jsx
frontend-junior/src\features\store\grnNotePrint.test.js
frontend-junior/src\features\store\InwardStockModal.test.jsx
frontend-junior/src\features\store\IssueOutwardModal.test.jsx
frontend-junior/src\features\store\materialIssueService.test.js
frontend-junior/src\features\store\receivingService.test.js
frontend-junior/src\features\store\storeService.register.test.js
frontend-junior/src\features\store\storeService.test.js
frontend-junior/src\hooks\usePermissions.test.jsx
frontend-junior/src\store\erpSlice.production.test.js
frontend-junior/src\utils\companyScope.test.js
frontend-junior/src\utils\csv.test.js
frontend-junior/src\utils\errors.safe.test.js
frontend-junior/src\utils\permissionsService.test.js
frontend-junior/src\utils\workspace.test.js
~~~
