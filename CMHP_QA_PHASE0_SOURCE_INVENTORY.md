# CMHP Phase 0 source inventory
These are source and resolver registrations. Runtime behavior is NOT TESTED. HTTP verbs shown are discovered handlers, with automatic HEAD and OPTIONS omitted. Django admin and URL aliases are included in the route count.

108 objects imported automatically (use -v 2 for details).

## Backend runtime registry (729 URL patterns, 101 project models)
~~~text
admin/ | [] | django.contrib.admin.sites.index | index
admin/login/ | [] | django.contrib.admin.sites.login | login
admin/logout/ | [] | django.contrib.admin.sites.logout | logout
admin/password_change/ | [] | django.contrib.admin.sites.password_change | password_change
admin/password_change/done/ | [] | django.contrib.admin.sites.password_change_done | password_change_done
admin/autocomplete/ | [] | django.contrib.admin.sites.autocomplete_view | autocomplete
admin/jsi18n/ | [] | django.contrib.admin.sites.i18n_javascript | jsi18n
admin/r/<path:content_type_id>/<path:object_id>/ | [] | django.contrib.contenttypes.views.shortcut | view_on_site
admin/auth/group/ | [] | django.contrib.admin.options.changelist_view | auth_group_changelist
admin/auth/group/add/ | [] | django.contrib.admin.options.add_view | auth_group_add
admin/auth/group/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | auth_group_history
admin/auth/group/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | auth_group_delete
admin/auth/group/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | auth_group_change
admin/auth/group/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/token_blacklist/outstandingtoken/ | [] | django.contrib.admin.options.changelist_view | token_blacklist_outstandingtoken_changelist
admin/token_blacklist/outstandingtoken/add/ | [] | django.contrib.admin.options.add_view | token_blacklist_outstandingtoken_add
admin/token_blacklist/outstandingtoken/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | token_blacklist_outstandingtoken_history
admin/token_blacklist/outstandingtoken/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | token_blacklist_outstandingtoken_delete
admin/token_blacklist/outstandingtoken/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | token_blacklist_outstandingtoken_change
admin/token_blacklist/outstandingtoken/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/token_blacklist/blacklistedtoken/ | [] | django.contrib.admin.options.changelist_view | token_blacklist_blacklistedtoken_changelist
admin/token_blacklist/blacklistedtoken/add/ | [] | django.contrib.admin.options.add_view | token_blacklist_blacklistedtoken_add
admin/token_blacklist/blacklistedtoken/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | token_blacklist_blacklistedtoken_history
admin/token_blacklist/blacklistedtoken/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | token_blacklist_blacklistedtoken_delete
admin/token_blacklist/blacklistedtoken/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | token_blacklist_blacklistedtoken_change
admin/token_blacklist/blacklistedtoken/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/companies/company/ | [] | django.contrib.admin.options.changelist_view | companies_company_changelist
admin/companies/company/add/ | [] | django.contrib.admin.options.add_view | companies_company_add
admin/companies/company/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | companies_company_history
admin/companies/company/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | companies_company_delete
admin/companies/company/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | companies_company_change
admin/companies/company/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/companies/companymembership/ | [] | django.contrib.admin.options.changelist_view | companies_companymembership_changelist
admin/companies/companymembership/add/ | [] | django.contrib.admin.options.add_view | companies_companymembership_add
admin/companies/companymembership/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | companies_companymembership_history
admin/companies/companymembership/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | companies_companymembership_delete
admin/companies/companymembership/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | companies_companymembership_change
admin/companies/companymembership/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/audit/auditlog/ | [] | django.contrib.admin.options.changelist_view | audit_auditlog_changelist
admin/audit/auditlog/add/ | [] | django.contrib.admin.options.add_view | audit_auditlog_add
admin/audit/auditlog/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | audit_auditlog_history
admin/audit/auditlog/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | audit_auditlog_delete
admin/audit/auditlog/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | audit_auditlog_change
admin/audit/auditlog/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/batch_plans/batchplan/ | [] | django.contrib.admin.options.changelist_view | batch_plans_batchplan_changelist
admin/batch_plans/batchplan/add/ | [] | django.contrib.admin.options.add_view | batch_plans_batchplan_add
admin/batch_plans/batchplan/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | batch_plans_batchplan_history
admin/batch_plans/batchplan/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | batch_plans_batchplan_delete
admin/batch_plans/batchplan/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | batch_plans_batchplan_change
admin/batch_plans/batchplan/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/batch_plans/batchnumberallocation/ | [] | django.contrib.admin.options.changelist_view | batch_plans_batchnumberallocation_changelist
admin/batch_plans/batchnumberallocation/add/ | [] | django.contrib.admin.options.add_view | batch_plans_batchnumberallocation_add
admin/batch_plans/batchnumberallocation/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | batch_plans_batchnumberallocation_history
admin/batch_plans/batchnumberallocation/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | batch_plans_batchnumberallocation_delete
admin/batch_plans/batchnumberallocation/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | batch_plans_batchnumberallocation_change
admin/batch_plans/batchnumberallocation/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/batch_plans/batchnumbersequencecounter/ | [] | django.contrib.admin.options.changelist_view | batch_plans_batchnumbersequencecounter_changelist
admin/batch_plans/batchnumbersequencecounter/add/ | [] | django.contrib.admin.options.add_view | batch_plans_batchnumbersequencecounter_add
admin/batch_plans/batchnumbersequencecounter/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | batch_plans_batchnumbersequencecounter_history
admin/batch_plans/batchnumbersequencecounter/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | batch_plans_batchnumbersequencecounter_delete
admin/batch_plans/batchnumbersequencecounter/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | batch_plans_batchnumbersequencecounter_change
admin/batch_plans/batchnumbersequencecounter/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/catalog/unitofmeasure/ | [] | django.contrib.admin.options.changelist_view | catalog_unitofmeasure_changelist
admin/catalog/unitofmeasure/add/ | [] | django.contrib.admin.options.add_view | catalog_unitofmeasure_add
admin/catalog/unitofmeasure/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | catalog_unitofmeasure_history
admin/catalog/unitofmeasure/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | catalog_unitofmeasure_delete
admin/catalog/unitofmeasure/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | catalog_unitofmeasure_change
admin/catalog/unitofmeasure/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/catalog/materialcategory/ | [] | django.contrib.admin.options.changelist_view | catalog_materialcategory_changelist
admin/catalog/materialcategory/add/ | [] | django.contrib.admin.options.add_view | catalog_materialcategory_add
admin/catalog/materialcategory/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | catalog_materialcategory_history
admin/catalog/materialcategory/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | catalog_materialcategory_delete
admin/catalog/materialcategory/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | catalog_materialcategory_change
admin/catalog/materialcategory/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/catalog/material/ | [] | django.contrib.admin.options.changelist_view | catalog_material_changelist
admin/catalog/material/add/ | [] | django.contrib.admin.options.add_view | catalog_material_add
admin/catalog/material/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | catalog_material_history
admin/catalog/material/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | catalog_material_delete
admin/catalog/material/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | catalog_material_change
admin/catalog/material/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/customers/customer/ | [] | django.contrib.admin.options.changelist_view | customers_customer_changelist
admin/customers/customer/add/ | [] | django.contrib.admin.options.add_view | customers_customer_add
admin/customers/customer/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | customers_customer_history
admin/customers/customer/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | customers_customer_delete
admin/customers/customer/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | customers_customer_change
admin/customers/customer/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/formula_imports/formulaimportbatch/ | [] | django.contrib.admin.options.changelist_view | formula_imports_formulaimportbatch_changelist
admin/formula_imports/formulaimportbatch/add/ | [] | django.contrib.admin.options.add_view | formula_imports_formulaimportbatch_add
admin/formula_imports/formulaimportbatch/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | formula_imports_formulaimportbatch_history
admin/formula_imports/formulaimportbatch/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | formula_imports_formulaimportbatch_delete
admin/formula_imports/formulaimportbatch/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | formula_imports_formulaimportbatch_change
admin/formula_imports/formulaimportbatch/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/formula_imports/formulaimportgroup/ | [] | django.contrib.admin.options.changelist_view | formula_imports_formulaimportgroup_changelist
admin/formula_imports/formulaimportgroup/add/ | [] | django.contrib.admin.options.add_view | formula_imports_formulaimportgroup_add
admin/formula_imports/formulaimportgroup/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | formula_imports_formulaimportgroup_history
admin/formula_imports/formulaimportgroup/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | formula_imports_formulaimportgroup_delete
admin/formula_imports/formulaimportgroup/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | formula_imports_formulaimportgroup_change
admin/formula_imports/formulaimportgroup/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/formulas/formula/ | [] | django.contrib.admin.options.changelist_view | formulas_formula_changelist
admin/formulas/formula/add/ | [] | django.contrib.admin.options.add_view | formulas_formula_add
admin/formulas/formula/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | formulas_formula_history
admin/formulas/formula/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | formulas_formula_delete
admin/formulas/formula/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | formulas_formula_change
admin/formulas/formula/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/formulas/formularevision/ | [] | django.contrib.admin.options.changelist_view | formulas_formularevision_changelist
admin/formulas/formularevision/add/ | [] | django.contrib.admin.options.add_view | formulas_formularevision_add
admin/formulas/formularevision/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | formulas_formularevision_history
admin/formulas/formularevision/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | formulas_formularevision_delete
admin/formulas/formularevision/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | formulas_formularevision_change
admin/formulas/formularevision/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/formulas/formulaline/ | [] | django.contrib.admin.options.changelist_view | formulas_formulaline_changelist
admin/formulas/formulaline/add/ | [] | django.contrib.admin.options.add_view | formulas_formulaline_add
admin/formulas/formulaline/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | formulas_formulaline_history
admin/formulas/formulaline/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | formulas_formulaline_delete
admin/formulas/formulaline/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | formulas_formulaline_change
admin/formulas/formulaline/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/formulas/formularevisioncontributor/ | [] | django.contrib.admin.options.changelist_view | formulas_formularevisioncontributor_changelist
admin/formulas/formularevisioncontributor/add/ | [] | django.contrib.admin.options.add_view | formulas_formularevisioncontributor_add
admin/formulas/formularevisioncontributor/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | formulas_formularevisioncontributor_history
admin/formulas/formularevisioncontributor/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | formulas_formularevisioncontributor_delete
admin/formulas/formularevisioncontributor/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | formulas_formularevisioncontributor_change
admin/formulas/formularevisioncontributor/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/formulas/formulaapprovalpolicy/ | [] | django.contrib.admin.options.changelist_view | formulas_formulaapprovalpolicy_changelist
admin/formulas/formulaapprovalpolicy/add/ | [] | django.contrib.admin.options.add_view | formulas_formulaapprovalpolicy_add
admin/formulas/formulaapprovalpolicy/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | formulas_formulaapprovalpolicy_history
admin/formulas/formulaapprovalpolicy/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | formulas_formulaapprovalpolicy_delete
admin/formulas/formulaapprovalpolicy/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | formulas_formulaapprovalpolicy_change
admin/formulas/formulaapprovalpolicy/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/stores/sharedstore/ | [] | django.contrib.admin.options.changelist_view | stores_sharedstore_changelist
admin/stores/sharedstore/add/ | [] | django.contrib.admin.options.add_view | stores_sharedstore_add
admin/stores/sharedstore/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | stores_sharedstore_history
admin/stores/sharedstore/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | stores_sharedstore_delete
admin/stores/sharedstore/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | stores_sharedstore_change
admin/stores/sharedstore/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/stores/storemembership/ | [] | django.contrib.admin.options.changelist_view | stores_storemembership_changelist
admin/stores/storemembership/add/ | [] | django.contrib.admin.options.add_view | stores_storemembership_add
admin/stores/storemembership/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | stores_storemembership_history
admin/stores/storemembership/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | stores_storemembership_delete
admin/stores/storemembership/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | stores_storemembership_change
admin/stores/storemembership/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/stores/storagelocation/ | [] | django.contrib.admin.options.changelist_view | stores_storagelocation_changelist
admin/stores/storagelocation/add/ | [] | django.contrib.admin.options.add_view | stores_storagelocation_add
admin/stores/storagelocation/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | stores_storagelocation_history
admin/stores/storagelocation/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | stores_storagelocation_delete
admin/stores/storagelocation/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | stores_storagelocation_change
admin/stores/storagelocation/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/material_imports/materialimportbatch/ | [] | django.contrib.admin.options.changelist_view | material_imports_materialimportbatch_changelist
admin/material_imports/materialimportbatch/add/ | [] | django.contrib.admin.options.add_view | material_imports_materialimportbatch_add
admin/material_imports/materialimportbatch/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | material_imports_materialimportbatch_history
admin/material_imports/materialimportbatch/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | material_imports_materialimportbatch_delete
admin/material_imports/materialimportbatch/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | material_imports_materialimportbatch_change
admin/material_imports/materialimportbatch/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/material_requisitions/materialrequisition/ | [] | django.contrib.admin.options.changelist_view | material_requisitions_materialrequisition_changelist
admin/material_requisitions/materialrequisition/add/ | [] | django.contrib.admin.options.add_view | material_requisitions_materialrequisition_add
admin/material_requisitions/materialrequisition/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | material_requisitions_materialrequisition_history
admin/material_requisitions/materialrequisition/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | material_requisitions_materialrequisition_delete
admin/material_requisitions/materialrequisition/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | material_requisitions_materialrequisition_change
admin/material_requisitions/materialrequisition/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/material_requisitions/materialrequisitionround/ | [] | django.contrib.admin.options.changelist_view | material_requisitions_materialrequisitionround_changelist
admin/material_requisitions/materialrequisitionround/add/ | [] | django.contrib.admin.options.add_view | material_requisitions_materialrequisitionround_add
admin/material_requisitions/materialrequisitionround/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | material_requisitions_materialrequisitionround_history
admin/material_requisitions/materialrequisitionround/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | material_requisitions_materialrequisitionround_delete
admin/material_requisitions/materialrequisitionround/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | material_requisitions_materialrequisitionround_change
admin/material_requisitions/materialrequisitionround/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/material_requisitions/materialrequisitionroundline/ | [] | django.contrib.admin.options.changelist_view | material_requisitions_materialrequisitionroundline_changelist
admin/material_requisitions/materialrequisitionroundline/add/ | [] | django.contrib.admin.options.add_view | material_requisitions_materialrequisitionroundline_add
admin/material_requisitions/materialrequisitionroundline/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | material_requisitions_materialrequisitionroundline_history
admin/material_requisitions/materialrequisitionroundline/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | material_requisitions_materialrequisitionroundline_delete
admin/material_requisitions/materialrequisitionroundline/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | material_requisitions_materialrequisitionroundline_change
admin/material_requisitions/materialrequisitionroundline/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/permissions/permissiondefinition/ | [] | django.contrib.admin.options.changelist_view | permissions_permissiondefinition_changelist
admin/permissions/permissiondefinition/add/ | [] | django.contrib.admin.options.add_view | permissions_permissiondefinition_add
admin/permissions/permissiondefinition/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | permissions_permissiondefinition_history
admin/permissions/permissiondefinition/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | permissions_permissiondefinition_delete
admin/permissions/permissiondefinition/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | permissions_permissiondefinition_change
admin/permissions/permissiondefinition/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/permissions/companyrole/ | [] | django.contrib.admin.options.changelist_view | permissions_companyrole_changelist
admin/permissions/companyrole/add/ | [] | django.contrib.admin.options.add_view | permissions_companyrole_add
admin/permissions/companyrole/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | permissions_companyrole_history
admin/permissions/companyrole/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | permissions_companyrole_delete
admin/permissions/companyrole/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | permissions_companyrole_change
admin/permissions/companyrole/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/permissions/storerole/ | [] | django.contrib.admin.options.changelist_view | permissions_storerole_changelist
admin/permissions/storerole/add/ | [] | django.contrib.admin.options.add_view | permissions_storerole_add
admin/permissions/storerole/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | permissions_storerole_history
admin/permissions/storerole/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | permissions_storerole_delete
admin/permissions/storerole/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | permissions_storerole_change
admin/permissions/storerole/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/permissions/storeroleassignment/ | [] | django.contrib.admin.options.changelist_view | permissions_storeroleassignment_changelist
admin/permissions/storeroleassignment/add/ | [] | django.contrib.admin.options.add_view | permissions_storeroleassignment_add
admin/permissions/storeroleassignment/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | permissions_storeroleassignment_history
admin/permissions/storeroleassignment/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | permissions_storeroleassignment_delete
admin/permissions/storeroleassignment/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | permissions_storeroleassignment_change
admin/permissions/storeroleassignment/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/permissions/membershiprole/ | [] | django.contrib.admin.options.changelist_view | permissions_membershiprole_changelist
admin/permissions/membershiprole/add/ | [] | django.contrib.admin.options.add_view | permissions_membershiprole_add
admin/permissions/membershiprole/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | permissions_membershiprole_history
admin/permissions/membershiprole/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | permissions_membershiprole_delete
admin/permissions/membershiprole/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | permissions_membershiprole_change
admin/permissions/membershiprole/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/product_imports/productimportbatch/ | [] | django.contrib.admin.options.changelist_view | product_imports_productimportbatch_changelist
admin/product_imports/productimportbatch/add/ | [] | django.contrib.admin.options.add_view | product_imports_productimportbatch_add
admin/product_imports/productimportbatch/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | product_imports_productimportbatch_history
admin/product_imports/productimportbatch/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | product_imports_productimportbatch_delete
admin/product_imports/productimportbatch/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | product_imports_productimportbatch_change
admin/product_imports/productimportbatch/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/products/product/ | [] | django.contrib.admin.options.changelist_view | products_product_changelist
admin/products/product/add/ | [] | django.contrib.admin.options.add_view | products_product_add
admin/products/product/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | products_product_history
admin/products/product/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | products_product_delete
admin/products/product/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | products_product_change
admin/products/product/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/purchasing/purchaserequest/ | [] | django.contrib.admin.options.changelist_view | purchasing_purchaserequest_changelist
admin/purchasing/purchaserequest/add/ | [] | django.contrib.admin.options.add_view | purchasing_purchaserequest_add
admin/purchasing/purchaserequest/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | purchasing_purchaserequest_history
admin/purchasing/purchaserequest/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | purchasing_purchaserequest_delete
admin/purchasing/purchaserequest/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | purchasing_purchaserequest_change
admin/purchasing/purchaserequest/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/purchasing/purchaserequestapprovalround/ | [] | django.contrib.admin.options.changelist_view | purchasing_purchaserequestapprovalround_changelist
admin/purchasing/purchaserequestapprovalround/add/ | [] | django.contrib.admin.options.add_view | purchasing_purchaserequestapprovalround_add
admin/purchasing/purchaserequestapprovalround/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | purchasing_purchaserequestapprovalround_history
admin/purchasing/purchaserequestapprovalround/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | purchasing_purchaserequestapprovalround_delete
admin/purchasing/purchaserequestapprovalround/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | purchasing_purchaserequestapprovalround_change
admin/purchasing/purchaserequestapprovalround/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/purchasing/purchaserequestapproval/ | [] | django.contrib.admin.options.changelist_view | purchasing_purchaserequestapproval_changelist
admin/purchasing/purchaserequestapproval/add/ | [] | django.contrib.admin.options.add_view | purchasing_purchaserequestapproval_add
admin/purchasing/purchaserequestapproval/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | purchasing_purchaserequestapproval_history
admin/purchasing/purchaserequestapproval/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | purchasing_purchaserequestapproval_delete
admin/purchasing/purchaserequestapproval/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | purchasing_purchaserequestapproval_change
admin/purchasing/purchaserequestapproval/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/purchasing/purchaseorder/ | [] | django.contrib.admin.options.changelist_view | purchasing_purchaseorder_changelist
admin/purchasing/purchaseorder/add/ | [] | django.contrib.admin.options.add_view | purchasing_purchaseorder_add
admin/purchasing/purchaseorder/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | purchasing_purchaseorder_history
admin/purchasing/purchaseorder/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | purchasing_purchaseorder_delete
admin/purchasing/purchaseorder/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | purchasing_purchaseorder_change
admin/purchasing/purchaseorder/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/purchasing/purchaseorderissuesnapshot/ | [] | django.contrib.admin.options.changelist_view | purchasing_purchaseorderissuesnapshot_changelist
admin/purchasing/purchaseorderissuesnapshot/add/ | [] | django.contrib.admin.options.add_view | purchasing_purchaseorderissuesnapshot_add
admin/purchasing/purchaseorderissuesnapshot/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | purchasing_purchaseorderissuesnapshot_history
admin/purchasing/purchaseorderissuesnapshot/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | purchasing_purchaseorderissuesnapshot_delete
admin/purchasing/purchaseorderissuesnapshot/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | purchasing_purchaseorderissuesnapshot_change
admin/purchasing/purchaseorderissuesnapshot/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/quality/incominginspection/ | [] | django.contrib.admin.options.changelist_view | quality_incominginspection_changelist
admin/quality/incominginspection/add/ | [] | django.contrib.admin.options.add_view | quality_incominginspection_add
admin/quality/incominginspection/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | quality_incominginspection_history
admin/quality/incominginspection/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | quality_incominginspection_delete
admin/quality/incominginspection/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | quality_incominginspection_change
admin/quality/incominginspection/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/quality/materialspecificationversion/ | [] | django.contrib.admin.options.changelist_view | quality_materialspecificationversion_changelist
admin/quality/materialspecificationversion/add/ | [] | django.contrib.admin.options.add_view | quality_materialspecificationversion_add
admin/quality/materialspecificationversion/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | quality_materialspecificationversion_history
admin/quality/materialspecificationversion/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | quality_materialspecificationversion_delete
admin/quality/materialspecificationversion/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | quality_materialspecificationversion_change
admin/quality/materialspecificationversion/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/quality/materialspecification/ | [] | django.contrib.admin.options.changelist_view | quality_materialspecification_changelist
admin/quality/materialspecification/add/ | [] | django.contrib.admin.options.add_view | quality_materialspecification_add
admin/quality/materialspecification/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | quality_materialspecification_history
admin/quality/materialspecification/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | quality_materialspecification_delete
admin/quality/materialspecification/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | quality_materialspecification_change
admin/quality/materialspecification/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/quotations/quotation/ | [] | django.contrib.admin.options.changelist_view | quotations_quotation_changelist
admin/quotations/quotation/add/ | [] | django.contrib.admin.options.add_view | quotations_quotation_add
admin/quotations/quotation/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | quotations_quotation_history
admin/quotations/quotation/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | quotations_quotation_delete
admin/quotations/quotation/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | quotations_quotation_change
admin/quotations/quotation/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/quotations/quotationline/ | [] | django.contrib.admin.options.changelist_view | quotations_quotationline_changelist
admin/quotations/quotationline/add/ | [] | django.contrib.admin.options.add_view | quotations_quotationline_add
admin/quotations/quotationline/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | quotations_quotationline_history
admin/quotations/quotationline/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | quotations_quotationline_delete
admin/quotations/quotationline/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | quotations_quotationline_change
admin/quotations/quotationline/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/receiving/containertype/ | [] | django.contrib.admin.options.changelist_view | receiving_containertype_changelist
admin/receiving/containertype/add/ | [] | django.contrib.admin.options.add_view | receiving_containertype_add
admin/receiving/containertype/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | receiving_containertype_history
admin/receiving/containertype/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | receiving_containertype_delete
admin/receiving/containertype/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | receiving_containertype_change
admin/receiving/containertype/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/receiving/goodsreceipt/ | [] | django.contrib.admin.options.changelist_view | receiving_goodsreceipt_changelist
admin/receiving/goodsreceipt/add/ | [] | django.contrib.admin.options.add_view | receiving_goodsreceipt_add
admin/receiving/goodsreceipt/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | receiving_goodsreceipt_history
admin/receiving/goodsreceipt/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | receiving_goodsreceipt_delete
admin/receiving/goodsreceipt/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | receiving_goodsreceipt_change
admin/receiving/goodsreceipt/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/sales_orders/salesorder/ | [] | django.contrib.admin.options.changelist_view | sales_orders_salesorder_changelist
admin/sales_orders/salesorder/add/ | [] | django.contrib.admin.options.add_view | sales_orders_salesorder_add
admin/sales_orders/salesorder/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | sales_orders_salesorder_history
admin/sales_orders/salesorder/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | sales_orders_salesorder_delete
admin/sales_orders/salesorder/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | sales_orders_salesorder_change
admin/sales_orders/salesorder/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/sales_orders/salesorderline/ | [] | django.contrib.admin.options.changelist_view | sales_orders_salesorderline_changelist
admin/sales_orders/salesorderline/add/ | [] | django.contrib.admin.options.add_view | sales_orders_salesorderline_add
admin/sales_orders/salesorderline/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | sales_orders_salesorderline_history
admin/sales_orders/salesorderline/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | sales_orders_salesorderline_delete
admin/sales_orders/salesorderline/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | sales_orders_salesorderline_change
admin/sales_orders/salesorderline/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/sales_orders/salesorderconfirmationpolicy/ | [] | django.contrib.admin.options.changelist_view | sales_orders_salesorderconfirmationpolicy_changelist
admin/sales_orders/salesorderconfirmationpolicy/add/ | [] | django.contrib.admin.options.add_view | sales_orders_salesorderconfirmationpolicy_add
admin/sales_orders/salesorderconfirmationpolicy/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | sales_orders_salesorderconfirmationpolicy_history
admin/sales_orders/salesorderconfirmationpolicy/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | sales_orders_salesorderconfirmationpolicy_delete
admin/sales_orders/salesorderconfirmationpolicy/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | sales_orders_salesorderconfirmationpolicy_change
admin/sales_orders/salesorderconfirmationpolicy/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/stock_movements/stockmovement/ | [] | django.contrib.admin.options.changelist_view | stock_movements_stockmovement_changelist
admin/stock_movements/stockmovement/add/ | [] | django.contrib.admin.options.add_view | stock_movements_stockmovement_add
admin/stock_movements/stockmovement/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | stock_movements_stockmovement_history
admin/stock_movements/stockmovement/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | stock_movements_stockmovement_delete
admin/stock_movements/stockmovement/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | stock_movements_stockmovement_change
admin/stock_movements/stockmovement/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/stock_movements/materialissue/ | [] | django.contrib.admin.options.changelist_view | stock_movements_materialissue_changelist
admin/stock_movements/materialissue/add/ | [] | django.contrib.admin.options.add_view | stock_movements_materialissue_add
admin/stock_movements/materialissue/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | stock_movements_materialissue_history
admin/stock_movements/materialissue/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | stock_movements_materialissue_delete
admin/stock_movements/materialissue/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | stock_movements_materialissue_change
admin/stock_movements/materialissue/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/stock_movements/materialissuemovement/ | [] | django.contrib.admin.options.changelist_view | stock_movements_materialissuemovement_changelist
admin/stock_movements/materialissuemovement/add/ | [] | django.contrib.admin.options.add_view | stock_movements_materialissuemovement_add
admin/stock_movements/materialissuemovement/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | stock_movements_materialissuemovement_history
admin/stock_movements/materialissuemovement/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | stock_movements_materialissuemovement_delete
admin/stock_movements/materialissuemovement/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | stock_movements_materialissuemovement_change
admin/stock_movements/materialissuemovement/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/store_preparation/storepreparation/ | [] | django.contrib.admin.options.changelist_view | store_preparation_storepreparation_changelist
admin/store_preparation/storepreparation/add/ | [] | django.contrib.admin.options.add_view | store_preparation_storepreparation_add
admin/store_preparation/storepreparation/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | store_preparation_storepreparation_history
admin/store_preparation/storepreparation/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | store_preparation_storepreparation_delete
admin/store_preparation/storepreparation/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | store_preparation_storepreparation_change
admin/store_preparation/storepreparation/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/suppliers/supplier/ | [] | django.contrib.admin.options.changelist_view | suppliers_supplier_changelist
admin/suppliers/supplier/add/ | [] | django.contrib.admin.options.add_view | suppliers_supplier_add
admin/suppliers/supplier/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | suppliers_supplier_history
admin/suppliers/supplier/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | suppliers_supplier_delete
admin/suppliers/supplier/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | suppliers_supplier_change
admin/suppliers/supplier/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/users/user/<id>/password/ | [] | django.contrib.auth.admin.user_change_password | auth_user_password_change
admin/users/user/ | [] | django.contrib.admin.options.changelist_view | users_user_changelist
admin/users/user/add/ | [] | django.contrib.auth.admin.add_view | users_user_add
admin/users/user/<path:object_id>/history/ | [] | django.contrib.admin.options.history_view | users_user_history
admin/users/user/<path:object_id>/delete/ | [] | django.contrib.admin.options.delete_view | users_user_delete
admin/users/user/<path:object_id>/change/ | [] | django.contrib.admin.options.change_view | users_user_change
admin/users/user/<path:object_id>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | django.views.generic.base.RedirectView | 
admin/^(?P<app_label>auth|token_blacklist|companies|audit|batch_plans|catalog|customers|formula_imports|formulas|stores|material_imports|material_requisitions|permissions|product_imports|products|purchasing|quality|quotations|receiving|sales_orders|stock_movements|store_preparation|suppliers|users)/$ | [] | django.contrib.admin.sites.app_index | app_list
admin/(?P<url>.*)$ | [] | django.contrib.admin.sites.catch_all_view | 
api/v1/health/ | ['GET'] | apps.common.views.health | health
api/v1/units/ | ['GET', 'POST'] | apps.catalog.views.UnitOfMeasureListCreateView | unit-list-create
api/v1/product-types/ | ['GET', 'POST'] | apps.catalog.views.ProductTypeListCreateView | product-type-list-create
api/v1/product-types/<int:product_type_id>/ | ['PATCH'] | apps.catalog.views.ProductTypeDetailView | product-type-detail
api/v1/units/<int:unit_id>/ | ['GET', 'PATCH'] | apps.catalog.views.UnitOfMeasureDetailView | unit-detail
api/v1/units/<int:unit_id>/activate/ | ['POST'] | apps.catalog.views.UnitOfMeasureActivateView | unit-activate
api/v1/units/<int:unit_id>/deactivate/ | ['POST'] | apps.catalog.views.UnitOfMeasureDeactivateView | unit-deactivate
api/v1/material-categories/ | ['GET', 'POST'] | apps.catalog.views.MaterialCategoryListCreateView | material-category-list-create
api/v1/material-categories/<int:category_id>/ | ['GET', 'PATCH'] | apps.catalog.views.MaterialCategoryDetailView | material-category-detail
api/v1/material-categories/<int:category_id>/activate/ | ['POST'] | apps.catalog.views.MaterialCategoryActivateView | material-category-activate
api/v1/material-categories/<int:category_id>/deactivate/ | ['POST'] | apps.catalog.views.MaterialCategoryDeactivateView | material-category-deactivate
api/v1/materials/ | ['GET', 'POST'] | apps.catalog.views.MaterialListCreateView | material-list-create
api/v1/materials/suppliers/ | ['GET'] | apps.catalog.views.MaterialSupplierOptionsView | material-supplier-options
api/v1/materials/<int:material_id>/ | ['GET', 'PATCH'] | apps.catalog.views.MaterialDetailView | material-detail
api/v1/materials/<int:material_id>/activate/ | ['POST'] | apps.catalog.views.MaterialActivateView | material-activate
api/v1/materials/<int:material_id>/deactivate/ | ['POST'] | apps.catalog.views.MaterialDeactivateView | material-deactivate
api/v1/container-types/ | ['GET', 'POST'] | apps.receiving.views.ContainerTypeListCreateView | container-type-list-create
api/v1/container-types/<int:container_type_id>/ | ['GET', 'PATCH'] | apps.receiving.views.ContainerTypeDetailView | container-type-detail
api/v1/container-types/<int:container_type_id>/activate/ | ['POST'] | apps.receiving.views.ContainerTypeActivateView | container-type-activate
api/v1/container-types/<int:container_type_id>/deactivate/ | ['POST'] | apps.receiving.views.ContainerTypeDeactivateView | container-type-deactivate
api/v1/materials/import-preview/ | ['POST'] | apps.material_imports.views.MaterialImportPreviewView | material-import-preview
api/v1/materials/import-preview/<int:batch_id>/ | ['GET'] | apps.material_imports.views.MaterialImportPreviewDetailView | material-import-preview-detail
api/v1/materials/import-commit/ | ['POST'] | apps.material_imports.views.MaterialImportCommitView | material-import-commit
api/v1/material-specifications/ | ['GET', 'POST'] | apps.quality.views.MaterialSpecificationListCreateView | material-specification-list-create
api/v1/material-specifications/<int:specification_id>/ | ['GET', 'PATCH'] | apps.quality.views.MaterialSpecificationDetailView | material-specification-detail
api/v1/material-specifications/<int:specification_id>/versions/ | ['GET', 'POST'] | apps.quality.views.SpecificationVersionListCreateView | material-specification-version-list-create
api/v1/material-specifications/<int:specification_id>/versions/<int:version_id>/ | ['GET', 'PATCH'] | apps.quality.views.SpecificationVersionDetailView | material-specification-version-detail
api/v1/auth/csrf/ | ['GET'] | apps.authentication.views.CsrfBootstrapView | auth-csrf
api/v1/auth/login/ | ['POST'] | apps.authentication.views.LoginView | auth-login
api/v1/auth/refresh/ | ['POST'] | apps.authentication.views.RefreshView | auth-refresh
api/v1/auth/logout/ | ['POST'] | apps.authentication.views.LogoutView | auth-logout
api/v1/auth/me/ | ['GET'] | apps.authentication.views.MeView | auth-me
api/v1/companies/<int:company_id>/batch-plans/planning-units/ | ['GET'] | apps.batch_plans.views.BatchPlanningUnitsView | batch-planning-units
api/v1/companies/<int:company_id>/batch-plans/eligible-revisions/ | ['GET'] | apps.batch_plans.views.BatchPlanningEligibleRevisionsView | batch-planning-eligible-revisions
api/v1/companies/<int:company_id>/batch-plans/ | ['GET', 'POST'] | apps.batch_plans.views.BatchPlanListCreateView | batch-plan-list-create
api/v1/companies/<int:company_id>/batch-plans/<int:plan_id>/ | ['GET', 'PATCH'] | apps.batch_plans.views.BatchPlanDetailView | batch-plan-detail
api/v1/companies/<int:company_id>/batch-plans/<int:plan_id>/requirement-preview/ | ['GET'] | apps.batch_plans.views.BatchPlanRequirementPreviewView | batch-plan-requirement-preview
api/v1/companies/<int:company_id>/batch-plans/<int:plan_id>/allocate-number/ | ['POST'] | apps.batch_plans.views.BatchPlanAllocateNumberView | batch-plan-allocate-number
api/v1/companies/<int:company_id>/batch-register/ | ['GET'] | apps.batch_register.views.BatchRegisterListView | batch-register-list
api/v1/companies/<int:company_id>/invoice-history/ | ['GET'] | apps.bmr.views.InvoiceHistoryView | invoice-history
api/v1/companies/<int:company_id>/invoice-history/<int:document_id>/ | ['GET'] | apps.bmr.views.InvoiceHistoryView | invoice-history-detail
api/v1/companies/<int:company_id>/batch-plans/<int:plan_id>/bmr/ | ['GET', 'POST'] | apps.bmr.views.BMRForPlanView | bmr-for-plan
api/v1/companies/<int:company_id>/bmr/<int:bmr_id>/lines/<int:line_id>/ | ['PATCH'] | apps.bmr.views.BMRLineDetailView | bmr-line-detail
api/v1/companies/<int:company_id>/bmr-documents/ | ['GET', 'POST'] | apps.bmr.views.BMRDocumentListCreateView | bmr-document-list-create
api/v1/companies/<int:company_id>/bmr-documents/<str:order_id>/ | ['GET'] | apps.bmr.views.BMRDocumentDetailView | bmr-document-detail
api/v1/companies/bmr-documents/ | ['GET', 'POST'] | apps.bmr.views.BMRDocumentListCreateView | bmr-document-list-create-general
api/v1/companies/bmr-documents/<str:order_id>/ | ['GET'] | apps.bmr.views.BMRDocumentDetailView | bmr-document-detail-general
api/v1/companies/<int:company_id>/production-statuses/ | ['GET', 'POST'] | apps.bmr.views.ProductionOrderStatusListCreateView | production-status-list-create
api/v1/companies/<int:company_id>/production-statuses/<str:order_id>/ | ['GET', 'PATCH'] | apps.bmr.views.ProductionOrderStatusDetailView | production-status-detail
api/v1/companies/<int:company_id>/production-statuses/<str:order_id>/qa-release/ | ['POST'] | apps.bmr.views.ProductionOrderQaReleaseView | production-status-qa-release
api/v1/companies/production-statuses/ | ['GET', 'POST'] | apps.bmr.views.ProductionOrderStatusListCreateView | production-status-list-create-general
api/v1/companies/production-statuses/<str:order_id>/ | ['GET', 'PATCH'] | apps.bmr.views.ProductionOrderStatusDetailView | production-status-detail-general
api/v1/companies/<int:company_id>/orders/<str:order_id>/send-to-records/ | ['POST'] | apps.bmr.views.OrderSendToRecordsActionView | order-send-to-records
api/v1/companies/orders/<str:order_id>/send-to-records/ | ['POST'] | apps.bmr.views.OrderSendToRecordsActionView | order-send-to-records-general
api/v1/companies/<int:company_id>/orders/<str:order_id>/dispatch-confirm/ | ['POST'] | apps.bmr.views.OrderDispatchConfirmActionView | order-dispatch-confirm
api/v1/companies/orders/<str:order_id>/dispatch-confirm/ | ['POST'] | apps.bmr.views.OrderDispatchConfirmActionView | order-dispatch-confirm-general
api/v1/companies/<int:company_id>/orders/<str:order_id>/dispatch/ | ['POST'] | apps.bmr.views.OrderDispatchActionView | order-dispatch
api/v1/companies/orders/<str:order_id>/dispatch/ | ['POST'] | apps.bmr.views.OrderDispatchActionView | order-dispatch-general
api/v1/companies/<int:company_id>/orders/<str:order_id>/return-to-production/ | ['POST'] | apps.bmr.views.OrderReturnToProductionActionView | order-return-to-production
api/v1/companies/orders/<str:order_id>/return-to-production/ | ['POST'] | apps.bmr.views.OrderReturnToProductionActionView | order-return-to-production-general
api/v1/companies/<int:company_id>/orders/<str:order_id>/back-to-coa/ | ['POST'] | apps.bmr.views.OrderBackToCoaActionView | order-back-to-coa
api/v1/companies/orders/<str:order_id>/back-to-coa/ | ['POST'] | apps.bmr.views.OrderBackToCoaActionView | order-back-to-coa-general
api/v1/companies/<int:company_id>/records/ | ['GET'] | apps.bmr.views.RecordsOrderListView | records-order-list
api/v1/companies/records/ | ['GET'] | apps.bmr.views.RecordsOrderListView | records-order-list-general
api/v1/companies/<int:company_id>/dispatch/tracking/ | ['GET'] | apps.bmr.views.DispatchTrackingListView | dispatch-tracking-list
api/v1/companies/dispatch/tracking/ | ['GET'] | apps.bmr.views.DispatchTrackingListView | dispatch-tracking-list-general
api/v1/companies/<int:company_id>/dispatch/records/ | ['GET'] | apps.bmr.views.DispatchRecordListView | dispatch-record-list
api/v1/companies/dispatch/records/ | ['GET'] | apps.bmr.views.DispatchRecordListView | dispatch-record-list-general
api/v1/companies/<int:company_id>/dispatch/ | ['GET'] | apps.bmr.views.RecordsOrderListView | dispatch-order-list
api/v1/companies/dispatch/ | ['GET'] | apps.bmr.views.RecordsOrderListView | dispatch-order-list-general
api/v1/companies/<int:company_id>/orders/<str:order_id>/documents/<str:doc_type>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | apps.bmr.views.OrderDocumentDetailView | order-document-detail
api/v1/companies/orders/<str:order_id>/documents/<str:doc_type>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | apps.bmr.views.OrderDocumentDetailView | order-document-detail-general
api/v1/companies/<int:company_id>/orders/<str:order_id>/documents/ | ['POST'] | apps.bmr.views.OrderDocumentSaveView | order-document-save
api/v1/companies/orders/<str:order_id>/documents/ | ['POST'] | apps.bmr.views.OrderDocumentSaveView | order-document-save-general
api/v1/companies/<int:company_id>/orders/<str:order_id>/upload/ | ['POST'] | apps.bmr.views.OrderDocumentUploadView | order-document-upload
api/v1/bmr/<int:company_id>/invoice-history/ | ['GET'] | apps.bmr.views.InvoiceHistoryView | invoice-history
api/v1/bmr/<int:company_id>/invoice-history/<int:document_id>/ | ['GET'] | apps.bmr.views.InvoiceHistoryView | invoice-history-detail
api/v1/bmr/<int:company_id>/batch-plans/<int:plan_id>/bmr/ | ['GET', 'POST'] | apps.bmr.views.BMRForPlanView | bmr-for-plan
api/v1/bmr/<int:company_id>/bmr/<int:bmr_id>/lines/<int:line_id>/ | ['PATCH'] | apps.bmr.views.BMRLineDetailView | bmr-line-detail
api/v1/bmr/<int:company_id>/bmr-documents/ | ['GET', 'POST'] | apps.bmr.views.BMRDocumentListCreateView | bmr-document-list-create
api/v1/bmr/<int:company_id>/bmr-documents/<str:order_id>/ | ['GET'] | apps.bmr.views.BMRDocumentDetailView | bmr-document-detail
api/v1/bmr/bmr-documents/ | ['GET', 'POST'] | apps.bmr.views.BMRDocumentListCreateView | bmr-document-list-create-general
api/v1/bmr/bmr-documents/<str:order_id>/ | ['GET'] | apps.bmr.views.BMRDocumentDetailView | bmr-document-detail-general
api/v1/bmr/<int:company_id>/production-statuses/ | ['GET', 'POST'] | apps.bmr.views.ProductionOrderStatusListCreateView | production-status-list-create
api/v1/bmr/<int:company_id>/production-statuses/<str:order_id>/ | ['GET', 'PATCH'] | apps.bmr.views.ProductionOrderStatusDetailView | production-status-detail
api/v1/bmr/<int:company_id>/production-statuses/<str:order_id>/qa-release/ | ['POST'] | apps.bmr.views.ProductionOrderQaReleaseView | production-status-qa-release
api/v1/bmr/production-statuses/ | ['GET', 'POST'] | apps.bmr.views.ProductionOrderStatusListCreateView | production-status-list-create-general
api/v1/bmr/production-statuses/<str:order_id>/ | ['GET', 'PATCH'] | apps.bmr.views.ProductionOrderStatusDetailView | production-status-detail-general
api/v1/bmr/<int:company_id>/orders/<str:order_id>/send-to-records/ | ['POST'] | apps.bmr.views.OrderSendToRecordsActionView | order-send-to-records
api/v1/bmr/orders/<str:order_id>/send-to-records/ | ['POST'] | apps.bmr.views.OrderSendToRecordsActionView | order-send-to-records-general
api/v1/bmr/<int:company_id>/orders/<str:order_id>/dispatch-confirm/ | ['POST'] | apps.bmr.views.OrderDispatchConfirmActionView | order-dispatch-confirm
api/v1/bmr/orders/<str:order_id>/dispatch-confirm/ | ['POST'] | apps.bmr.views.OrderDispatchConfirmActionView | order-dispatch-confirm-general
api/v1/bmr/<int:company_id>/orders/<str:order_id>/dispatch/ | ['POST'] | apps.bmr.views.OrderDispatchActionView | order-dispatch
api/v1/bmr/orders/<str:order_id>/dispatch/ | ['POST'] | apps.bmr.views.OrderDispatchActionView | order-dispatch-general
api/v1/bmr/<int:company_id>/orders/<str:order_id>/return-to-production/ | ['POST'] | apps.bmr.views.OrderReturnToProductionActionView | order-return-to-production
api/v1/bmr/orders/<str:order_id>/return-to-production/ | ['POST'] | apps.bmr.views.OrderReturnToProductionActionView | order-return-to-production-general
api/v1/bmr/<int:company_id>/orders/<str:order_id>/back-to-coa/ | ['POST'] | apps.bmr.views.OrderBackToCoaActionView | order-back-to-coa
api/v1/bmr/orders/<str:order_id>/back-to-coa/ | ['POST'] | apps.bmr.views.OrderBackToCoaActionView | order-back-to-coa-general
api/v1/bmr/<int:company_id>/records/ | ['GET'] | apps.bmr.views.RecordsOrderListView | records-order-list
api/v1/bmr/records/ | ['GET'] | apps.bmr.views.RecordsOrderListView | records-order-list-general
api/v1/bmr/<int:company_id>/dispatch/tracking/ | ['GET'] | apps.bmr.views.DispatchTrackingListView | dispatch-tracking-list
api/v1/bmr/dispatch/tracking/ | ['GET'] | apps.bmr.views.DispatchTrackingListView | dispatch-tracking-list-general
api/v1/bmr/<int:company_id>/dispatch/records/ | ['GET'] | apps.bmr.views.DispatchRecordListView | dispatch-record-list
api/v1/bmr/dispatch/records/ | ['GET'] | apps.bmr.views.DispatchRecordListView | dispatch-record-list-general
api/v1/bmr/<int:company_id>/dispatch/ | ['GET'] | apps.bmr.views.RecordsOrderListView | dispatch-order-list
api/v1/bmr/dispatch/ | ['GET'] | apps.bmr.views.RecordsOrderListView | dispatch-order-list-general
api/v1/bmr/<int:company_id>/orders/<str:order_id>/documents/<str:doc_type>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | apps.bmr.views.OrderDocumentDetailView | order-document-detail
api/v1/bmr/orders/<str:order_id>/documents/<str:doc_type>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | apps.bmr.views.OrderDocumentDetailView | order-document-detail-general
api/v1/bmr/<int:company_id>/orders/<str:order_id>/documents/ | ['POST'] | apps.bmr.views.OrderDocumentSaveView | order-document-save
api/v1/bmr/orders/<str:order_id>/documents/ | ['POST'] | apps.bmr.views.OrderDocumentSaveView | order-document-save-general
api/v1/bmr/<int:company_id>/orders/<str:order_id>/upload/ | ['POST'] | apps.bmr.views.OrderDocumentUploadView | order-document-upload
api/v1/<int:company_id>/invoice-history/ | ['GET'] | apps.bmr.views.InvoiceHistoryView | invoice-history
api/v1/<int:company_id>/invoice-history/<int:document_id>/ | ['GET'] | apps.bmr.views.InvoiceHistoryView | invoice-history-detail
api/v1/<int:company_id>/batch-plans/<int:plan_id>/bmr/ | ['GET', 'POST'] | apps.bmr.views.BMRForPlanView | bmr-for-plan
api/v1/<int:company_id>/bmr/<int:bmr_id>/lines/<int:line_id>/ | ['PATCH'] | apps.bmr.views.BMRLineDetailView | bmr-line-detail
api/v1/<int:company_id>/bmr-documents/ | ['GET', 'POST'] | apps.bmr.views.BMRDocumentListCreateView | bmr-document-list-create
api/v1/<int:company_id>/bmr-documents/<str:order_id>/ | ['GET'] | apps.bmr.views.BMRDocumentDetailView | bmr-document-detail
api/v1/bmr-documents/ | ['GET', 'POST'] | apps.bmr.views.BMRDocumentListCreateView | bmr-document-list-create-general
api/v1/bmr-documents/<str:order_id>/ | ['GET'] | apps.bmr.views.BMRDocumentDetailView | bmr-document-detail-general
api/v1/<int:company_id>/production-statuses/ | ['GET', 'POST'] | apps.bmr.views.ProductionOrderStatusListCreateView | production-status-list-create
api/v1/<int:company_id>/production-statuses/<str:order_id>/ | ['GET', 'PATCH'] | apps.bmr.views.ProductionOrderStatusDetailView | production-status-detail
api/v1/<int:company_id>/production-statuses/<str:order_id>/qa-release/ | ['POST'] | apps.bmr.views.ProductionOrderQaReleaseView | production-status-qa-release
api/v1/production-statuses/ | ['GET', 'POST'] | apps.bmr.views.ProductionOrderStatusListCreateView | production-status-list-create-general
api/v1/production-statuses/<str:order_id>/ | ['GET', 'PATCH'] | apps.bmr.views.ProductionOrderStatusDetailView | production-status-detail-general
api/v1/<int:company_id>/orders/<str:order_id>/send-to-records/ | ['POST'] | apps.bmr.views.OrderSendToRecordsActionView | order-send-to-records
api/v1/orders/<str:order_id>/send-to-records/ | ['POST'] | apps.bmr.views.OrderSendToRecordsActionView | order-send-to-records-general
api/v1/<int:company_id>/orders/<str:order_id>/dispatch-confirm/ | ['POST'] | apps.bmr.views.OrderDispatchConfirmActionView | order-dispatch-confirm
api/v1/orders/<str:order_id>/dispatch-confirm/ | ['POST'] | apps.bmr.views.OrderDispatchConfirmActionView | order-dispatch-confirm-general
api/v1/<int:company_id>/orders/<str:order_id>/dispatch/ | ['POST'] | apps.bmr.views.OrderDispatchActionView | order-dispatch
api/v1/orders/<str:order_id>/dispatch/ | ['POST'] | apps.bmr.views.OrderDispatchActionView | order-dispatch-general
api/v1/<int:company_id>/orders/<str:order_id>/return-to-production/ | ['POST'] | apps.bmr.views.OrderReturnToProductionActionView | order-return-to-production
api/v1/orders/<str:order_id>/return-to-production/ | ['POST'] | apps.bmr.views.OrderReturnToProductionActionView | order-return-to-production-general
api/v1/<int:company_id>/orders/<str:order_id>/back-to-coa/ | ['POST'] | apps.bmr.views.OrderBackToCoaActionView | order-back-to-coa
api/v1/orders/<str:order_id>/back-to-coa/ | ['POST'] | apps.bmr.views.OrderBackToCoaActionView | order-back-to-coa-general
api/v1/<int:company_id>/records/ | ['GET'] | apps.bmr.views.RecordsOrderListView | records-order-list
api/v1/records/ | ['GET'] | apps.bmr.views.RecordsOrderListView | records-order-list-general
api/v1/<int:company_id>/dispatch/tracking/ | ['GET'] | apps.bmr.views.DispatchTrackingListView | dispatch-tracking-list
api/v1/dispatch/tracking/ | ['GET'] | apps.bmr.views.DispatchTrackingListView | dispatch-tracking-list-general
api/v1/<int:company_id>/dispatch/records/ | ['GET'] | apps.bmr.views.DispatchRecordListView | dispatch-record-list
api/v1/dispatch/records/ | ['GET'] | apps.bmr.views.DispatchRecordListView | dispatch-record-list-general
api/v1/<int:company_id>/dispatch/ | ['GET'] | apps.bmr.views.RecordsOrderListView | dispatch-order-list
api/v1/dispatch/ | ['GET'] | apps.bmr.views.RecordsOrderListView | dispatch-order-list-general
api/v1/<int:company_id>/orders/<str:order_id>/documents/<str:doc_type>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | apps.bmr.views.OrderDocumentDetailView | order-document-detail
api/v1/orders/<str:order_id>/documents/<str:doc_type>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | apps.bmr.views.OrderDocumentDetailView | order-document-detail-general
api/v1/<int:company_id>/orders/<str:order_id>/documents/ | ['POST'] | apps.bmr.views.OrderDocumentSaveView | order-document-save
api/v1/orders/<str:order_id>/documents/ | ['POST'] | apps.bmr.views.OrderDocumentSaveView | order-document-save-general
api/v1/<int:company_id>/orders/<str:order_id>/upload/ | ['POST'] | apps.bmr.views.OrderDocumentUploadView | order-document-upload
api/<int:company_id>/invoice-history/ | ['GET'] | apps.bmr.views.InvoiceHistoryView | invoice-history
api/<int:company_id>/invoice-history/<int:document_id>/ | ['GET'] | apps.bmr.views.InvoiceHistoryView | invoice-history-detail
api/<int:company_id>/batch-plans/<int:plan_id>/bmr/ | ['GET', 'POST'] | apps.bmr.views.BMRForPlanView | bmr-for-plan
api/<int:company_id>/bmr/<int:bmr_id>/lines/<int:line_id>/ | ['PATCH'] | apps.bmr.views.BMRLineDetailView | bmr-line-detail
api/<int:company_id>/bmr-documents/ | ['GET', 'POST'] | apps.bmr.views.BMRDocumentListCreateView | bmr-document-list-create
api/<int:company_id>/bmr-documents/<str:order_id>/ | ['GET'] | apps.bmr.views.BMRDocumentDetailView | bmr-document-detail
api/bmr-documents/ | ['GET', 'POST'] | apps.bmr.views.BMRDocumentListCreateView | bmr-document-list-create-general
api/bmr-documents/<str:order_id>/ | ['GET'] | apps.bmr.views.BMRDocumentDetailView | bmr-document-detail-general
api/<int:company_id>/production-statuses/ | ['GET', 'POST'] | apps.bmr.views.ProductionOrderStatusListCreateView | production-status-list-create
api/<int:company_id>/production-statuses/<str:order_id>/ | ['GET', 'PATCH'] | apps.bmr.views.ProductionOrderStatusDetailView | production-status-detail
api/<int:company_id>/production-statuses/<str:order_id>/qa-release/ | ['POST'] | apps.bmr.views.ProductionOrderQaReleaseView | production-status-qa-release
api/production-statuses/ | ['GET', 'POST'] | apps.bmr.views.ProductionOrderStatusListCreateView | production-status-list-create-general
api/production-statuses/<str:order_id>/ | ['GET', 'PATCH'] | apps.bmr.views.ProductionOrderStatusDetailView | production-status-detail-general
api/<int:company_id>/orders/<str:order_id>/send-to-records/ | ['POST'] | apps.bmr.views.OrderSendToRecordsActionView | order-send-to-records
api/orders/<str:order_id>/send-to-records/ | ['POST'] | apps.bmr.views.OrderSendToRecordsActionView | order-send-to-records-general
api/<int:company_id>/orders/<str:order_id>/dispatch-confirm/ | ['POST'] | apps.bmr.views.OrderDispatchConfirmActionView | order-dispatch-confirm
api/orders/<str:order_id>/dispatch-confirm/ | ['POST'] | apps.bmr.views.OrderDispatchConfirmActionView | order-dispatch-confirm-general
api/<int:company_id>/orders/<str:order_id>/dispatch/ | ['POST'] | apps.bmr.views.OrderDispatchActionView | order-dispatch
api/orders/<str:order_id>/dispatch/ | ['POST'] | apps.bmr.views.OrderDispatchActionView | order-dispatch-general
api/<int:company_id>/orders/<str:order_id>/return-to-production/ | ['POST'] | apps.bmr.views.OrderReturnToProductionActionView | order-return-to-production
api/orders/<str:order_id>/return-to-production/ | ['POST'] | apps.bmr.views.OrderReturnToProductionActionView | order-return-to-production-general
api/<int:company_id>/orders/<str:order_id>/back-to-coa/ | ['POST'] | apps.bmr.views.OrderBackToCoaActionView | order-back-to-coa
api/orders/<str:order_id>/back-to-coa/ | ['POST'] | apps.bmr.views.OrderBackToCoaActionView | order-back-to-coa-general
api/<int:company_id>/records/ | ['GET'] | apps.bmr.views.RecordsOrderListView | records-order-list
api/records/ | ['GET'] | apps.bmr.views.RecordsOrderListView | records-order-list-general
api/<int:company_id>/dispatch/tracking/ | ['GET'] | apps.bmr.views.DispatchTrackingListView | dispatch-tracking-list
api/dispatch/tracking/ | ['GET'] | apps.bmr.views.DispatchTrackingListView | dispatch-tracking-list-general
api/<int:company_id>/dispatch/records/ | ['GET'] | apps.bmr.views.DispatchRecordListView | dispatch-record-list
api/dispatch/records/ | ['GET'] | apps.bmr.views.DispatchRecordListView | dispatch-record-list-general
api/<int:company_id>/dispatch/ | ['GET'] | apps.bmr.views.RecordsOrderListView | dispatch-order-list
api/dispatch/ | ['GET'] | apps.bmr.views.RecordsOrderListView | dispatch-order-list-general
api/<int:company_id>/orders/<str:order_id>/documents/<str:doc_type>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | apps.bmr.views.OrderDocumentDetailView | order-document-detail
api/orders/<str:order_id>/documents/<str:doc_type>/ | ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'] | apps.bmr.views.OrderDocumentDetailView | order-document-detail-general
api/<int:company_id>/orders/<str:order_id>/documents/ | ['POST'] | apps.bmr.views.OrderDocumentSaveView | order-document-save
api/orders/<str:order_id>/documents/ | ['POST'] | apps.bmr.views.OrderDocumentSaveView | order-document-save-general
api/<int:company_id>/orders/<str:order_id>/upload/ | ['POST'] | apps.bmr.views.OrderDocumentUploadView | order-document-upload
api/v1/companies/ | ['GET', 'POST'] | apps.companies.views.CompanyListCreateView | company-list-create
api/v1/companies/mine/ | ['GET'] | apps.companies.views.MyCompaniesView | companies-mine
api/v1/companies/<int:company_id>/ | ['GET', 'PATCH'] | apps.companies.views.CompanyDetailView | company-detail
api/v1/companies/<int:company_id>/activate/ | ['POST'] | apps.companies.views.CompanyActivateView | company-activate
api/v1/companies/<int:company_id>/deactivate/ | ['POST'] | apps.companies.views.CompanyDeactivateView | company-deactivate
api/v1/companies/<int:company_id>/my-permissions/ | ['GET'] | apps.permissions.views.MyCompanyPermissionsView | company-my-permissions
api/v1/companies/<int:company_id>/roles/ | ['GET', 'POST'] | apps.permissions.views.CompanyRoleListCreateView | company-role-list-create
api/v1/companies/<int:company_id>/roles/<int:role_id>/ | ['GET', 'PATCH'] | apps.permissions.views.CompanyRoleDetailView | company-role-detail
api/v1/companies/<int:company_id>/roles/<int:role_id>/activate/ | ['POST'] | apps.permissions.views.CompanyRoleActivateView | company-role-activate
api/v1/companies/<int:company_id>/roles/<int:role_id>/deactivate/ | ['POST'] | apps.permissions.views.CompanyRoleDeactivateView | company-role-deactivate
api/v1/companies/<int:company_id>/roles/<int:role_id>/permissions/ | ['PUT'] | apps.permissions.views.RolePermissionsView | company-role-permissions
api/v1/companies/<int:company_id>/customers/import-preview/ | ['POST'] | apps.customers.views.CustomerImportPreviewView | customer-import-preview
api/v1/companies/<int:company_id>/customers/import-commit/ | ['POST'] | apps.customers.views.CustomerImportCommitView | customer-import-commit
api/v1/companies/<int:company_id>/customers/ | ['GET', 'POST'] | apps.customers.views.CustomerListCreateView | customer-list-create
api/v1/companies/<int:company_id>/customers/<int:customer_id>/ | ['GET', 'PATCH', 'DELETE'] | apps.customers.views.CustomerDetailView | customer-detail
api/v1/companies/<int:company_id>/customers/<int:customer_id>/activate/ | ['POST'] | apps.customers.views.CustomerActivateView | customer-activate
api/v1/companies/<int:company_id>/customers/<int:customer_id>/deactivate/ | ['POST'] | apps.customers.views.CustomerDeactivateView | customer-deactivate
api/v1/companies/<int:company_id>/formulas/import-preview/ | ['POST'] | apps.formula_imports.views.FormulaImportPreviewView | formula-import-preview
api/v1/companies/<int:company_id>/formulas/import-preview/<int:batch_id>/ | ['GET'] | apps.formula_imports.views.FormulaImportPreviewDetailView | formula-import-preview-detail
api/v1/companies/<int:company_id>/formulas/import-commit/ | ['POST'] | apps.formula_imports.views.FormulaImportCommitView | formula-import-commit
api/v1/companies/<int:company_id>/formula-approval-policy/ | ['GET', 'PATCH'] | apps.formulas.views.ApprovalPolicyView | formula-approval-policy
api/v1/companies/<int:company_id>/formulas/<int:formula_id>/revisions/<int:revision_id>/submit/ | ['POST'] | apps.formulas.views.RevisionSubmitView | formula-revision-submit
api/v1/companies/<int:company_id>/formulas/<int:formula_id>/revisions/<int:revision_id>/reject/ | ['POST'] | apps.formulas.views.RevisionRejectView | formula-revision-reject
api/v1/companies/<int:company_id>/formulas/<int:formula_id>/revisions/<int:revision_id>/approve/ | ['POST'] | apps.formulas.views.RevisionApproveView | formula-revision-approve
api/v1/companies/<int:company_id>/formulas/<int:formula_id>/revisions/<int:revision_id>/approval-preview/ | ['GET'] | apps.formulas.views.RevisionApprovalPreviewView | formula-revision-approval-preview
api/v1/companies/<int:company_id>/formulas/ | ['GET', 'POST'] | apps.formulas.views.FormulaListCreateView | formula-list-create
api/v1/companies/<int:company_id>/formulas/<int:formula_id>/ | ['GET', 'PATCH'] | apps.formulas.views.FormulaDetailView | formula-detail
api/v1/companies/<int:company_id>/formulas/<int:formula_id>/revisions/ | ['GET', 'POST'] | apps.formulas.views.RevisionListCreateView | formula-revision-list-create
api/v1/companies/<int:company_id>/formulas/<int:formula_id>/revisions/<int:revision_id>/ | ['GET', 'PATCH'] | apps.formulas.views.RevisionDetailView | formula-revision-detail
api/v1/companies/<int:company_id>/formulas/<int:formula_id>/revisions/<int:revision_id>/requirement-preview/ | ['GET'] | apps.formulas.views.RevisionRequirementPreviewView | formula-revision-requirement-preview
api/v1/companies/<int:company_id>/formula-slips/ | ['GET', 'POST'] | apps.formulas.views.ProductFormulaSlipView | product-formula-slips
api/v1/companies/<int:company_id>/products/import-preview/ | ['POST'] | apps.product_imports.views.ProductImportPreviewView | product-import-preview
api/v1/companies/<int:company_id>/products/import-preview/<int:batch_id>/ | ['GET'] | apps.product_imports.views.ProductImportPreviewDetailView | product-import-preview-detail
api/v1/companies/<int:company_id>/products/import-commit/ | ['POST'] | apps.product_imports.views.ProductImportCommitView | product-import-commit
api/v1/companies/<int:company_id>/products/ | ['GET', 'POST'] | apps.products.views.ProductListCreateView | product-list-create
api/v1/companies/<int:company_id>/products/<int:product_id>/ | ['GET', 'PATCH', 'DELETE'] | apps.products.views.ProductDetailView | product-detail
api/v1/companies/<int:company_id>/products/<int:product_id>/activate/ | ['POST'] | apps.products.views.ProductActivateView | product-activate
api/v1/companies/<int:company_id>/products/<int:product_id>/deactivate/ | ['POST'] | apps.products.views.ProductDeactivateView | product-deactivate
api/v1/companies/<int:company_id>/purchase-requests/ | ['GET', 'POST'] | apps.purchasing.views.PurchaseRequestListCreateView | purchase-request-list-create
api/v1/companies/<int:company_id>/purchase-requests/<int:request_id>/ | ['GET', 'PATCH'] | apps.purchasing.views.PurchaseRequestDetailView | purchase-request-detail
api/v1/companies/<int:company_id>/purchase-requests/<int:request_id>/submit/ | ['POST'] | apps.purchasing.views.PurchaseRequestSubmitView | purchase-request-submit
api/v1/companies/<int:company_id>/purchase-requests/<int:request_id>/cancel/ | ['POST'] | apps.purchasing.views.PurchaseRequestCancelView | purchase-request-cancel
api/v1/companies/<int:company_id>/purchase-requests/<int:request_id>/approve/ | ['POST'] | apps.purchasing.views.PurchaseRequestApproveView | purchase-request-approve
api/v1/companies/<int:company_id>/purchase-requests/<int:request_id>/reject/ | ['POST'] | apps.purchasing.views.PurchaseRequestRejectView | purchase-request-reject
api/v1/companies/<int:company_id>/purchase-requests/<int:request_id>/revise/ | ['POST'] | apps.purchasing.views.PurchaseRequestReviseView | purchase-request-revise
api/v1/companies/<int:company_id>/purchase-orders/ | ['GET', 'POST'] | apps.purchasing.views.PurchaseOrderListCreateView | purchase-order-list-create
api/v1/companies/<int:company_id>/purchase-orders/<int:order_id>/ | ['GET', 'PATCH'] | apps.purchasing.views.PurchaseOrderDetailView | purchase-order-detail
api/v1/companies/<int:company_id>/purchase-orders/<int:order_id>/cancel/ | ['POST'] | apps.purchasing.views.PurchaseOrderCancelView | purchase-order-cancel
api/v1/companies/<int:company_id>/purchase-orders/<int:order_id>/issue/ | ['POST'] | apps.purchasing.views.PurchaseOrderIssueView | purchase-order-issue
api/v1/companies/<int:company_id>/suppliers/ | ['GET'] | apps.purchasing.views.PurchasingSupplierListView | purchasing-supplier-list
api/v1/companies/<int:company_id>/quotations/ | ['GET', 'POST'] | apps.quotations.views.QuotationListCreateView | quotation-list-create
api/v1/companies/<int:company_id>/quotations/<int:quotation_id>/ | ['GET', 'PATCH'] | apps.quotations.views.QuotationDetailView | quotation-detail
api/v1/companies/<int:company_id>/sales-orders/ | ['GET', 'POST'] | apps.sales_orders.views.SalesOrderListCreateView | sales-order-list-create
api/v1/companies/<int:company_id>/sales-orders/<int:sales_order_id>/ | ['GET', 'PATCH', 'DELETE'] | apps.sales_orders.views.SalesOrderDetailView | sales-order-detail
api/v1/companies/<int:company_id>/sales-orders/<int:sales_order_id>/workflow-stage/ | ['PATCH'] | apps.sales_orders.views.SalesOrderWorkflowStageView | sales-order-workflow-stage
api/v1/companies/<int:company_id>/sales-orders/<int:sales_order_id>/confirmation-preview/ | ['GET'] | apps.sales_orders.views.SalesOrderConfirmationPreviewView | sales-order-confirmation-preview
api/v1/companies/<int:company_id>/sales-orders/<int:sales_order_id>/confirm/ | ['POST'] | apps.sales_orders.views.SalesOrderConfirmView | sales-order-confirm
api/v1/companies/<int:company_id>/sales-order-confirmation-policy/ | ['GET', 'PATCH'] | apps.sales_orders.views.ConfirmationPolicyView | sales-order-confirmation-policy
api/v1/companies/<int:company_id>/hrms/dashboard/summary/ | ['GET'] | apps.hrms.views.DashboardSummaryView | hrms-dashboard-summary
api/v1/companies/<int:company_id>/hrms/employees/ | ['GET', 'POST'] | apps.hrms.views.EmployeeListCreateView | hrms-employee-list-create
api/v1/companies/<int:company_id>/hrms/employees/<int:user_id>/ | ['GET', 'PATCH', 'DELETE'] | apps.hrms.views.EmployeeDetailView | hrms-employee-detail
api/v1/companies/<int:company_id>/hrms/employees/<int:user_id>/activate/ | ['POST'] | apps.hrms.views.EmployeeActivateView | hrms-employee-activate
api/v1/companies/<int:company_id>/hrms/employees/<int:user_id>/deactivate/ | ['POST'] | apps.hrms.views.EmployeeDeactivateView | hrms-employee-deactivate
api/v1/companies/<int:company_id>/hrms/departments/ | ['GET', 'POST'] | apps.hrms.views.DepartmentListCreateView | hrms-department-list-create
api/v1/companies/<int:company_id>/hrms/departments/<int:pk>/ | ['GET', 'PUT', 'PATCH', 'DELETE'] | apps.hrms.views.DepartmentDetailView | hrms-department-detail
api/v1/companies/<int:company_id>/hrms/designations/ | ['GET', 'POST'] | apps.hrms.views.DesignationListCreateView | hrms-designation-list-create
api/v1/companies/<int:company_id>/hrms/designations/<int:pk>/ | ['GET', 'PUT', 'PATCH', 'DELETE'] | apps.hrms.views.DesignationDetailView | hrms-designation-detail
api/v1/companies/<int:company_id>/hrms/shifts/ | ['GET', 'POST'] | apps.hrms.views.ShiftListCreateView | hrms-shift-list-create
api/v1/companies/<int:company_id>/hrms/shifts/<int:pk>/ | ['GET', 'PUT', 'PATCH', 'DELETE'] | apps.hrms.views.ShiftDetailView | hrms-shift-detail
api/v1/companies/<int:company_id>/hrms/holidays/ | ['GET', 'POST'] | apps.hrms.views.HolidayListCreateView | hrms-holiday-list-create
api/v1/companies/<int:company_id>/hrms/holidays/<int:pk>/ | ['GET', 'PUT', 'PATCH', 'DELETE'] | apps.hrms.views.HolidayDetailView | hrms-holiday-detail
api/v1/companies/<int:company_id>/hrms/leave-types/ | ['GET', 'POST'] | apps.hrms.views.LeaveTypeListCreateView | hrms-leavetype-list-create
api/v1/companies/<int:company_id>/hrms/leave-types/<int:pk>/ | ['GET', 'PUT', 'PATCH', 'DELETE'] | apps.hrms.views.LeaveTypeDetailView | hrms-leavetype-detail
api/v1/companies/<int:company_id>/hrms/attendance/ | ['GET', 'POST'] | apps.hrms.views.AttendanceListCreateView | hrms-attendance-list-create
api/v1/companies/<int:company_id>/hrms/attendance/<int:pk>/ | ['GET', 'PUT', 'PATCH', 'DELETE'] | apps.hrms.views.AttendanceDetailView | hrms-attendance-detail
api/v1/companies/<int:company_id>/hrms/attendance/check-in/ | ['POST'] | apps.hrms.views.AttendanceCheckInView | hrms-attendance-check-in
api/v1/companies/<int:company_id>/hrms/attendance/check-out/ | ['POST'] | apps.hrms.views.AttendanceCheckOutView | hrms-attendance-check-out
api/v1/companies/<int:company_id>/hrms/attendance/regularizations/ | ['GET', 'POST'] | apps.hrms.views.AttendanceRegularizationListCreateView | hrms-regularization-list-create
api/v1/companies/<int:company_id>/hrms/attendance/regularizations/<int:reg_id>/decision/ | ['POST'] | apps.hrms.views.AttendanceRegularizationDecisionView | hrms-regularization-decision
api/v1/companies/<int:company_id>/hrms/leave-requests/ | ['GET', 'POST'] | apps.hrms.views.LeaveRequestListCreateView | hrms-leaverequest-list-create
api/v1/companies/<int:company_id>/hrms/leave-requests/<int:request_id>/decision/ | ['POST'] | apps.hrms.views.LeaveRequestDecisionView | hrms-leaverequest-decision
api/v1/companies/<int:company_id>/hrms/leave-requests/<int:request_id>/cancel/ | ['POST'] | apps.hrms.views.LeaveRequestCancelView | hrms-leaverequest-cancel
api/v1/companies/<int:company_id>/hrms/salary-structures/ | ['GET', 'POST'] | apps.hrms.views.SalaryStructureListCreateView | hrms-salarystructure-list-create
api/v1/companies/<int:company_id>/hrms/salary-structures/<int:pk>/ | ['GET', 'PUT', 'PATCH', 'DELETE'] | apps.hrms.views.SalaryStructureDetailView | hrms-salarystructure-detail
api/v1/companies/<int:company_id>/hrms/payroll/records/ | ['GET'] | apps.hrms.views.PayrollRecordListView | hrms-payroll-record-list
api/v1/companies/<int:company_id>/hrms/payroll/process/ | ['POST'] | apps.hrms.views.PayrollProcessView | hrms-payroll-process
api/v1/companies/<int:company_id>/hrms/payroll/mark-paid/ | ['POST'] | apps.hrms.views.PayrollMarkPaidView | hrms-payroll-mark-paid
api/v1/companies/<int:company_id>/hrms/payroll/mark-unpaid/ | ['POST'] | apps.hrms.views.PayrollMarkUnpaidView | hrms-payroll-mark-unpaid
api/v1/permissions/ | ['GET'] | apps.permissions.views.PermissionCatalogView | permission-catalog
api/v1/stores/ | ['GET', 'POST'] | apps.stores.views.StoreListCreateView | store-list-create
api/v1/stores/mine/ | ['GET'] | apps.stores.views.MyStoresView | stores-mine
api/v1/stores/<int:store_id>/ | ['GET', 'PATCH'] | apps.stores.views.StoreDetailView | store-detail
api/v1/stores/<int:store_id>/activate/ | ['POST'] | apps.stores.views.StoreActivateView | store-activate
api/v1/stores/<int:store_id>/deactivate/ | ['POST'] | apps.stores.views.StoreDeactivateView | store-deactivate
api/v1/stores/<int:store_id>/my-permissions/ | ['GET'] | apps.permissions.views.MyStorePermissionsView | store-my-permissions
api/v1/stores/<int:store_id>/overview/ | ['GET'] | apps.stores.views.StoreOverviewView | store-overview
api/v1/stores/<int:store_id>/summary/ | ['GET'] | apps.stores.views.StoreSummaryView | store-summary
api/v1/stores/<int:store_id>/roles/ | ['GET', 'POST'] | apps.permissions.views.StoreRoleListCreateView | store-role-list-create
api/v1/stores/<int:store_id>/roles/<int:role_id>/ | ['GET', 'PATCH'] | apps.permissions.views.StoreRoleDetailView | store-role-detail
api/v1/stores/<int:store_id>/roles/<int:role_id>/activate/ | ['POST'] | apps.permissions.views.StoreRoleActivateView | store-role-activate
api/v1/stores/<int:store_id>/roles/<int:role_id>/deactivate/ | ['POST'] | apps.permissions.views.StoreRoleDeactivateView | store-role-deactivate
api/v1/stores/<int:store_id>/roles/<int:role_id>/permissions/ | ['PUT'] | apps.permissions.views.StoreRolePermissionsView | store-role-permissions
api/v1/stores/<int:store_id>/memberships/ | ['GET', 'POST'] | apps.stores.views.StoreMembershipListCreateView | store-membership-list-create
api/v1/stores/<int:store_id>/memberships/<int:membership_id>/deactivate/ | ['POST'] | apps.stores.views.StoreMembershipDeactivateView | store-membership-deactivate
api/v1/stores/<int:store_id>/memberships/<int:membership_id>/roles/ | ['GET', 'POST'] | apps.stores.views.StoreRoleAssignmentListCreateView | store-membership-roles
api/v1/stores/<int:store_id>/memberships/<int:membership_id>/roles/<int:assignment_id>/deactivate/ | ['POST'] | apps.stores.views.StoreRoleAssignmentDeactivateView | store-membership-role-deactivate
api/v1/stores/<int:store_id>/locations/ | ['GET', 'POST'] | apps.stores.views.StorageLocationListCreateView | store-location-list-create
api/v1/stores/<int:store_id>/locations/<int:location_id>/ | ['GET', 'PATCH'] | apps.stores.views.StorageLocationDetailView | store-location-detail
api/v1/stores/<int:store_id>/locations/<int:location_id>/activate/ | ['POST'] | apps.stores.views.StorageLocationActivateView | store-location-activate
api/v1/stores/<int:store_id>/locations/<int:location_id>/deactivate/ | ['POST'] | apps.stores.views.StorageLocationDeactivateView | store-location-deactivate
api/v1/stores/<int:store_id>/materials/<int:material_id>/reorder-setting/ | ['GET', 'PUT'] | apps.catalog.views.MaterialReorderSettingView | material-reorder-setting
api/v1/stores/<int:store_id>/material-requisitions/ | ['GET', 'POST'] | apps.material_requisitions.views.MaterialRequisitionListCreateView | material-requisition-list-create
api/v1/stores/<int:store_id>/material-requisitions/<int:requisition_id>/ | ['GET', 'PATCH'] | apps.material_requisitions.views.MaterialRequisitionDetailView | material-requisition-detail
api/v1/stores/<int:store_id>/material-requisitions/<int:requisition_id>/submit/ | ['POST'] | apps.material_requisitions.views.MaterialRequisitionSubmitView | material-requisition-submit
api/v1/stores/<int:store_id>/batch-plans/<int:plan_id>/requisition-status/ | ['GET'] | apps.material_requisitions.views.BatchPlanRequisitionStatusView | batch-plan-requisition-status
api/v1/stores/<int:store_id>/material-requisitions/<int:requisition_id>/approve/ | ['POST'] | apps.material_requisitions.views.MaterialRequisitionApproveView | material-requisition-approve
api/v1/stores/<int:store_id>/material-requisitions/<int:requisition_id>/reject/ | ['POST'] | apps.material_requisitions.views.MaterialRequisitionRejectView | material-requisition-reject
api/v1/stores/<int:store_id>/material-requisitions/<int:requisition_id>/revise/ | ['POST'] | apps.material_requisitions.views.MaterialRequisitionReviseView | material-requisition-revise
api/v1/stores/<int:store_id>/purchase-orders/ | ['GET', 'POST'] | apps.purchasing.store_views.StorePurchaseOrderListCreateView | store-purchase-order-list-create
api/v1/stores/<int:store_id>/purchase-orders/<int:order_id>/ | ['GET', 'PATCH'] | apps.purchasing.store_views.StorePurchaseOrderDetailView | store-purchase-order-detail
api/v1/stores/<int:store_id>/purchase-orders/<int:order_id>/issue/ | ['POST'] | apps.purchasing.store_views.StorePurchaseOrderIssueView | store-purchase-order-issue
api/v1/stores/<int:store_id>/purchase-orders/<int:order_id>/cancel/ | ['POST'] | apps.purchasing.store_views.StorePurchaseOrderCancelView | store-purchase-order-cancel
api/v1/stores/<int:store_id>/purchasing-suppliers/ | ['GET'] | apps.purchasing.store_views.StorePurchasingSupplierListView | store-purchasing-suppliers
api/v1/stores/<int:store_id>/goods-receipts/ | ['GET', 'POST'] | apps.receiving.views.GoodsReceiptListCreateView | goods-receipt-list-create
api/v1/stores/<int:store_id>/goods-receipts/eligible-purchase-orders/ | ['GET'] | apps.receiving.views.EligiblePurchaseOrdersView | goods-receipt-eligible-purchase-orders
api/v1/stores/<int:store_id>/goods-receipts/<int:receipt_id>/ | ['GET', 'PATCH'] | apps.receiving.views.GoodsReceiptDetailView | goods-receipt-detail
api/v1/stores/<int:store_id>/goods-receipts/<int:receipt_id>/post/ | ['POST'] | apps.receiving.views.GoodsReceiptPostView | goods-receipt-post
api/v1/stores/<int:store_id>/goods-receipts/<int:receipt_id>/cancel/ | ['POST'] | apps.receiving.views.GoodsReceiptCancelView | goods-receipt-cancel
api/v1/stores/<int:store_id>/incoming-inspections/ | ['GET', 'POST'] | apps.quality.views.IncomingInspectionListCreateView | incoming-inspection-list-create
api/v1/stores/<int:store_id>/incoming-inspections/eligible-receipt-lines/ | ['GET'] | apps.quality.views.EligibleReceiptLinesView | incoming-inspection-eligible-receipt-lines
api/v1/stores/<int:store_id>/incoming-inspections/<int:inspection_id>/ | ['GET', 'PATCH'] | apps.quality.views.IncomingInspectionDetailView | incoming-inspection-detail
api/v1/stores/<int:store_id>/incoming-inspections/<int:inspection_id>/submit/ | ['POST'] | apps.quality.views.IncomingInspectionSubmitView | incoming-inspection-submit
api/v1/stores/<int:store_id>/incoming-inspections/<int:inspection_id>/cancel/ | ['POST'] | apps.quality.views.IncomingInspectionCancelView | incoming-inspection-cancel
api/v1/companies/<int:company_id>/control-samples/pending-batches/ | ['GET'] | apps.quality.control_sample_views.PendingRetentionBatchView | pending-retention-batches
api/v1/companies/<int:company_id>/control-samples/ | ['GET', 'POST'] | apps.quality.control_sample_views.ControlSampleListCreateView | control-sample-list-create
api/v1/companies/<int:company_id>/control-samples/<int:sample_id>/ | ['GET', 'PATCH', 'DELETE'] | apps.quality.control_sample_views.ControlSampleDetailView | control-sample-detail
api/v1/companies/<int:company_id>/control-samples/<int:sample_id>/dispose/ | ['POST'] | apps.quality.control_sample_views.ControlSampleDisposeView | control-sample-dispose
api/v1/companies/<int:company_id>/finished-goods/ | ['GET', 'POST'] | apps.quality.finished_goods_views.FinishedGoodsListView | finished-goods-list
api/v1/companies/<int:company_id>/finished-goods/<int:stock_id>/bay/ | ['PATCH'] | apps.quality.finished_goods_views.FinishedGoodsBayView | finished-goods-bay
api/v1/companies/<int:company_id>/finished-goods/<int:stock_id>/allocations/ | ['POST'] | apps.quality.finished_goods_views.FinishedGoodsAllocationView | finished-goods-allocate
api/v1/companies/<int:company_id>/batch-quality/ | ['GET', 'POST'] | apps.quality.batch_quality_views.BatchQualityCaseListCreateView | batch-quality-list-create
api/v1/companies/<int:company_id>/batch-quality/<int:case_id>/ | ['GET'] | apps.quality.batch_quality_views.BatchQualityCaseDetailView | batch-quality-detail
api/v1/companies/<int:company_id>/batch-quality/<int:case_id>/qc-decisions/ | ['POST'] | apps.quality.batch_quality_views.BatchQualityQcDecisionView | batch-quality-qc-decision
api/v1/companies/<int:company_id>/batch-quality/<int:case_id>/qa-release/ | ['POST'] | apps.quality.batch_quality_views.BatchQualityQaReleaseView | batch-quality-qa-release
api/v1/companies/<int:company_id>/batch-quality/<int:case_id>/coa/ | ['POST'] | apps.quality.batch_quality_views.BatchQualityCoaView | batch-quality-coa-open
api/v1/companies/<int:company_id>/batch-quality/<int:case_id>/coa-decisions/ | ['POST'] | apps.quality.batch_quality_views.BatchQualityCoaDecisionView | batch-quality-coa-decision
api/v1/companies/<int:company_id>/batch-quality/<int:case_id>/packaging-complete/ | ['POST'] | apps.quality.batch_quality_views.BatchQualityPackagingCompleteView | batch-quality-packaging-complete
api/v1/companies/<int:company_id>/batch-quality/<int:case_id>/packaging-decisions/ | ['POST'] | apps.quality.batch_quality_views.BatchQualityPackagingDecisionView | batch-quality-packaging-decision
api/v1/companies/<int:company_id>/documents/summary/ | ['GET'] | apps.quality.document_views.DocumentSummaryView | document-summary
api/v1/companies/<int:company_id>/documents/eligible-batches/ | ['GET'] | apps.quality.document_views.EligibleBatchesView | document-eligible-batches
api/v1/companies/<int:company_id>/documents/bmr/ | ['GET', 'POST'] | apps.quality.document_views.BMRDocumentListView | bmr-document-list
api/v1/companies/<int:company_id>/documents/bmr/<int:attachment_id>/ | ['GET'] | apps.quality.document_views.BMRDocumentDetailView | bmr-document-detail
api/v1/companies/<int:company_id>/documents/bmr/<int:attachment_id>/download/ | ['GET'] | apps.quality.document_views.BMRDocumentDownloadView | bmr-document-download
api/v1/companies/<int:company_id>/documents/bmr/<int:attachment_id>/versions/ | ['GET'] | apps.quality.document_views.BMRDocumentVersionsView | bmr-document-versions
api/v1/companies/<int:company_id>/documents/coa/ | ['GET', 'POST'] | apps.quality.document_views.COADocumentListView | coa-document-list
api/v1/companies/<int:company_id>/documents/coa/<int:coa_id>/ | ['GET'] | apps.quality.document_views.COADocumentDetailView | coa-document-detail
api/v1/companies/<int:company_id>/documents/coa/<int:coa_id>/download/ | ['GET'] | apps.quality.document_views.COADocumentDownloadView | coa-document-download
api/v1/companies/<int:company_id>/documents/coa/<int:coa_id>/approve/ | ['POST'] | apps.quality.document_views.COADocumentApproveView | coa-document-approve
api/v1/companies/<int:company_id>/documents/coa/<int:coa_id>/reject/ | ['POST'] | apps.quality.document_views.COADocumentRejectView | coa-document-reject
api/v1/companies/<int:company_id>/documents/coa/<int:coa_id>/versions/ | ['GET'] | apps.quality.document_views.COADocumentVersionsView | coa-document-versions
api/v1/companies/<int:company_id>/qc-slips/ | ['GET', 'POST'] | apps.quality.qc_slip_views.QcSlipRecordListCreateView | qc-slip-list-create-company
api/v1/companies/<int:company_id>/qc-slips/<str:order_id>/status/ | ['POST'] | apps.quality.qc_slip_views.QcSlipStatusUpdateView | qc-slip-status-company
api/v1/companies/slips/ | ['GET', 'POST'] | apps.quality.qc_slip_views.QcSlipRecordListCreateView | qc-slip-list-create-general
api/v1/companies/slips/<str:order_id>/status/ | ['POST'] | apps.quality.qc_slip_views.QcSlipStatusUpdateView | qc-slip-status-general
api/v1/qc/<int:company_id>/qc-slips/ | ['GET', 'POST'] | apps.quality.qc_slip_views.QcSlipRecordListCreateView | qc-slip-list-create-company
api/v1/qc/<int:company_id>/qc-slips/<str:order_id>/status/ | ['POST'] | apps.quality.qc_slip_views.QcSlipStatusUpdateView | qc-slip-status-company
api/v1/qc/slips/ | ['GET', 'POST'] | apps.quality.qc_slip_views.QcSlipRecordListCreateView | qc-slip-list-create-general
api/v1/qc/slips/<str:order_id>/status/ | ['POST'] | apps.quality.qc_slip_views.QcSlipStatusUpdateView | qc-slip-status-general
api/v1/stores/<int:store_id>/material-stock-summary/ | ['GET'] | apps.stock_movements.views.MaterialStockSummaryView | material-stock-summary
api/v1/stores/<int:store_id>/stock-movements/ | ['GET'] | apps.stock_movements.views.StockMovementListView | stock-movement-list
api/v1/stores/<int:store_id>/stock-balances/ | ['GET'] | apps.stock_movements.views.StockBalanceListView | stock-balance-list
api/v1/stores/<int:store_id>/materials/<int:material_id>/register/ | ['GET'] | apps.stock_movements.views.MaterialRegisterView | material-register
api/v1/stores/<int:store_id>/material-issues/available/ | ['GET'] | apps.stock_movements.views.AvailableToIssueView | material-issue-available
api/v1/stores/<int:store_id>/material-issues/ | ['GET', 'POST'] | apps.stock_movements.views.MaterialIssueListCreateView | material-issue-list-create
api/v1/stores/<int:store_id>/material-issues/<int:issue_id>/ | ['GET', 'PATCH'] | apps.stock_movements.views.MaterialIssueDetailView | material-issue-detail
api/v1/stores/<int:store_id>/material-issues/<int:issue_id>/post/ | ['POST'] | apps.stock_movements.views.MaterialIssuePostView | material-issue-post
api/v1/stores/<int:store_id>/material-issues/<int:issue_id>/cancel/ | ['POST'] | apps.stock_movements.views.MaterialIssueCancelView | material-issue-cancel
api/v1/stores/<int:store_id>/material-issue-movements/ | ['GET'] | apps.stock_movements.views.MaterialIssueMovementListView | material-issue-movement-list
api/v1/stores/<int:store_id>/production-custody/ | ['GET'] | apps.stock_movements.views.ProductionCustodyListView | production-custody-list
api/v1/stores/<int:store_id>/production-custody/<int:custody_id>/ | ['GET'] | apps.stock_movements.views.ProductionCustodyDetailView | production-custody-detail
api/v1/stores/<int:store_id>/production-custody/<int:custody_id>/consume/ | ['POST'] | apps.stock_movements.views.ProductionCustodyConsumeView | production-custody-consume
api/v1/stores/<int:store_id>/production-custody/<int:custody_id>/classify-defect/ | ['POST'] | apps.stock_movements.views.ProductionCustodyClassifyDefectView | production-custody-classify-defect
api/v1/stores/<int:store_id>/production-custody/<int:custody_id>/return/ | ['POST'] | apps.stock_movements.views.ProductionCustodyReturnView | production-custody-return
api/v1/stores/<int:store_id>/production-custody/<int:custody_id>/dispose/ | ['POST'] | apps.stock_movements.views.ProductionCustodyDisposeView | production-custody-dispose
api/v1/stores/<int:store_id>/material-returns/ | ['GET'] | apps.stock_movements.views.MaterialReturnListView | material-return-list
api/v1/stores/<int:store_id>/material-returns/<int:return_id>/disposition/ | ['POST'] | apps.stock_movements.views.MaterialReturnDispositionView | material-return-disposition
api/v1/stores/<int:store_id>/stock-movements/<int:movement_id>/quality-status/ | ['POST'] | apps.stock_movements.views.LotQualityStatusView | lot-quality-status
api/v1/stores/<int:store_id>/physical-count-drafts/ | ['GET', 'POST'] | apps.stock_movements.views.PhysicalCountDraftListCreateView | physical-count-draft-list-create
api/v1/stores/<int:store_id>/cutover-stock-drafts/ | ['GET', 'POST'] | apps.stock_movements.views.CutoverStockDraftListCreateView | cutover-stock-draft-list-create
api/v1/stores/<int:store_id>/preparations/ | ['GET', 'POST'] | apps.store_preparation.views.StorePreparationListCreateView | store-preparation-list-create
api/v1/stores/<int:store_id>/preparations/<int:preparation_id>/ | ['GET', 'PATCH'] | apps.store_preparation.views.StorePreparationDetailView | store-preparation-detail
api/v1/suppliers/ | ['GET', 'POST'] | apps.suppliers.views.SupplierListCreateView | supplier-list-create
api/v1/suppliers/<int:supplier_id>/ | ['GET', 'PATCH', 'DELETE'] | apps.suppliers.views.SupplierDetailView | supplier-detail
api/v1/suppliers/<int:supplier_id>/activate/ | ['POST'] | apps.suppliers.views.SupplierActivateView | supplier-activate
api/v1/suppliers/<int:supplier_id>/deactivate/ | ['POST'] | apps.suppliers.views.SupplierDeactivateView | supplier-deactivate
api/v1/users/ | ['GET', 'POST'] | apps.users.views.UserListCreateView | user-list-create
api/v1/users/<int:user_id>/ | ['GET', 'PATCH'] | apps.users.views.UserDetailView | user-detail
api/v1/users/<int:user_id>/activate/ | ['POST'] | apps.users.views.UserActivateView | user-activate
api/v1/users/<int:user_id>/deactivate/ | ['POST'] | apps.users.views.UserDeactivateView | user-deactivate
api/v1/users/<int:user_id>/set-password/ | ['POST'] | apps.users.views.UserSetPasswordView | user-set-password
api/v1/users/<int:user_id>/memberships/ | ['GET', 'POST'] | apps.users.views.MembershipListCreateView | user-memberships
api/v1/users/<int:user_id>/memberships/<int:membership_id>/deactivate/ | ['POST'] | apps.users.views.MembershipDeactivateView | user-membership-deactivate
api/v1/users/<int:user_id>/memberships/<int:membership_id>/roles/ | ['GET', 'POST'] | apps.users.views.RoleAssignmentListCreateView | user-membership-roles
api/v1/users/<int:user_id>/memberships/<int:membership_id>/roles/<int:assignment_id>/deactivate/ | ['POST'] | apps.users.views.RoleAssignmentDeactivateView | user-membership-role-deactivate
^media/(?P<path>.*)$ | [] | django.views.static.serve | 
~~~
## Project models
~~~text
audit.AuditLog apps.audit.models audit_auditlog
batch_plans.BatchPlan apps.batch_plans.models batch_plans_batchplan
batch_plans.BatchNumberSequenceCounter apps.batch_plans.models batch_plans_batchnumbersequencecounter
batch_plans.BatchNumberAllocation apps.batch_plans.models batch_plans_batchnumberallocation
catalog.UnitOfMeasure apps.catalog.models catalog_unitofmeasure
catalog.MaterialCategory apps.catalog.models catalog_materialcategory
catalog.Material apps.catalog.models catalog_material
catalog.MaterialReorderSetting apps.catalog.models catalog_materialreordersetting
catalog.ProductType apps.catalog.models catalog_producttype
companies.Company apps.companies.models companies_company
companies.CompanyMembership apps.companies.models companies_companymembership
customers.Customer apps.customers.models customers_customer
formula_imports.FormulaImportBatch apps.formula_imports.models formula_imports_formulaimportbatch
formula_imports.FormulaImportGroup apps.formula_imports.models formula_imports_formulaimportgroup
formula_imports.FormulaImportLine apps.formula_imports.models formula_imports_formulaimportline
formulas.Formula apps.formulas.models formulas_formula
formulas.FormulaRevision apps.formulas.models formulas_formularevision
formulas.FormulaRevisionContributor apps.formulas.models formulas_formularevisioncontributor
formulas.FormulaApprovalPolicy apps.formulas.models formulas_formulaapprovalpolicy
formulas.FormulaLine apps.formulas.models formulas_formulaline
formulas.ProductFormulaSlip apps.formulas.models formulas_productformulaslip
stores.SharedStore apps.stores.models stores_sharedstore
stores.StoreMembership apps.stores.models stores_storemembership
stores.StorageLocation apps.stores.models stores_storagelocation
material_imports.MaterialImportBatch apps.material_imports.models material_imports_materialimportbatch
material_imports.MaterialImportRow apps.material_imports.models material_imports_materialimportrow
material_requisitions.MaterialRequisition apps.material_requisitions.models material_requisitions_materialrequisition
material_requisitions.MaterialRequisitionLine apps.material_requisitions.models material_requisitions_materialrequisitionline
material_requisitions.MaterialRequisitionRound apps.material_requisitions.models material_requisitions_materialrequisitionround
material_requisitions.MaterialRequisitionRoundLine apps.material_requisitions.models material_requisitions_materialrequisitionroundline
permissions.PermissionDefinition apps.permissions.models permissions_permissiondefinition
permissions.CompanyRole apps.permissions.models permissions_companyrole
permissions.MembershipRole apps.permissions.models permissions_membershiprole
permissions.StoreRole apps.permissions.models permissions_storerole
permissions.StoreRoleAssignment apps.permissions.models permissions_storeroleassignment
product_imports.ProductImportBatch apps.product_imports.models product_imports_productimportbatch
product_imports.ProductImportRow apps.product_imports.models product_imports_productimportrow
products.Product apps.products.models products_product
purchasing.PurchaseRequest apps.purchasing.models purchasing_purchaserequest
purchasing.PurchaseRequestLine apps.purchasing.models purchasing_purchaserequestline
purchasing.PurchaseRequestApprovalRound apps.purchasing.models purchasing_purchaserequestapprovalround
purchasing.PurchaseRequestApprovalRoundLine apps.purchasing.models purchasing_purchaserequestapprovalroundline
purchasing.PurchaseRequestApproval apps.purchasing.models purchasing_purchaserequestapproval
purchasing.PurchaseOrder apps.purchasing.models purchasing_purchaseorder
purchasing.PurchaseOrderLine apps.purchasing.models purchasing_purchaseorderline
purchasing.PurchaseOrderIssueSnapshot apps.purchasing.models purchasing_purchaseorderissuesnapshot
purchasing.PurchaseOrderIssueLineSnapshot apps.purchasing.models purchasing_purchaseorderissuelinesnapshot
quality.IncomingInspection apps.quality.models quality_incominginspection
quality.InspectionObservation apps.quality.models quality_inspectionobservation
quality.MaterialSpecification apps.quality.models quality_materialspecification
quality.MaterialSpecificationVersion apps.quality.models quality_materialspecificationversion
quality.SpecificationTest apps.quality.models quality_specificationtest
quality.ControlSample apps.quality.models quality_controlsample
quality.BatchQualityCase apps.quality.models quality_batchqualitycase
quality.BatchQualityDecision apps.quality.models quality_batchqualitydecision
quality.FinishedGoodsStock apps.quality.models quality_finishedgoodsstock
quality.COADocumentAttachment apps.quality.models quality_coadocumentattachment
quality.QcSlipRecord apps.quality.models quality_qcsliprecord
quality.FinishedGoodsPlacement apps.quality.models quality_finishedgoodsplacement
quality.FinishedGoodsAllocation apps.quality.models quality_finishedgoodsallocation
quotations.Quotation apps.quotations.models quotations_quotation
quotations.QuotationLine apps.quotations.models quotations_quotationline
receiving.ContainerType apps.receiving.models receiving_containertype
receiving.GoodsReceipt apps.receiving.models receiving_goodsreceipt
receiving.GoodsReceiptLine apps.receiving.models receiving_goodsreceiptline
sales_orders.SalesOrder apps.sales_orders.models sales_orders_salesorder
sales_orders.SalesOrderLine apps.sales_orders.models sales_orders_salesorderline
sales_orders.SalesOrderConfirmationPolicy apps.sales_orders.models sales_orders_salesorderconfirmationpolicy
stock_movements.StockMovement apps.stock_movements.models stock_movements_stockmovement
stock_movements.LotQualityStatus apps.stock_movements.models stock_movements_lotqualitystatus
stock_movements.AnalyticalReportSequence apps.stock_movements.models stock_movements_analyticalreportsequence
stock_movements.MaterialIssue apps.stock_movements.models stock_movements_materialissue
stock_movements.MaterialIssueLine apps.stock_movements.models stock_movements_materialissueline
stock_movements.MaterialIssueMovement apps.stock_movements.models stock_movements_materialissuemovement
stock_movements.ProductionCustody apps.stock_movements.models stock_movements_productioncustody
stock_movements.ProductionFloorEvent apps.stock_movements.models stock_movements_productionfloorevent
stock_movements.MaterialReturn apps.stock_movements.models stock_movements_materialreturn
stock_movements.PhysicalCountDraft apps.stock_movements.models stock_movements_physicalcountdraft
stock_movements.CutoverStockDraft apps.stock_movements.models stock_movements_cutoverstockdraft
store_preparation.StorePreparation apps.store_preparation.models store_preparation_storepreparation
bmr.BatchManufacturingRecord apps.bmr.models bmr_batchmanufacturingrecord
bmr.BMRLine apps.bmr.models bmr_bmrline
bmr.BMRDocument apps.bmr.models bmr_bmrdocument
bmr.ProductionOrderStatus apps.bmr.models bmr_productionorderstatus
bmr.BMRDocumentAttachment apps.bmr.models bmr_bmrdocumentattachment
bmr.OrderDocumentRecord apps.bmr.models bmr_orderdocumentrecord
bmr.OrderDispatchAuditLog apps.bmr.models bmr_orderdispatchauditlog
bmr.DispatchRecord apps.bmr.models bmr_dispatchrecord
suppliers.Supplier apps.suppliers.models suppliers_supplier
users.User apps.users.models users_user
hrms.Department apps.hrms.models hrms_department
hrms.Designation apps.hrms.models hrms_designation
hrms.Shift apps.hrms.models hrms_shift
hrms.Holiday apps.hrms.models hrms_holiday
hrms.LeaveType apps.hrms.models hrms_leavetype
hrms.EmployeeProfile apps.hrms.models hrms_employeeprofile
hrms.AttendanceRecord apps.hrms.models hrms_attendancerecord
hrms.AttendanceRegularization apps.hrms.models hrms_attendanceregularization
hrms.LeaveRequest apps.hrms.models hrms_leaverequest
hrms.SalaryStructure apps.hrms.models hrms_salarystructure
hrms.PayrollRecord apps.hrms.models hrms_payrollrecord
~~~

## Frontend route and inventory entry points
~~~text
frontend-junior/src/routes/AppRoutes.jsx:132:        path="/"
frontend-junior/src/routes/AppRoutes.jsx:153:          path="/login"
frontend-junior/src/routes/AppRoutes.jsx:175:          path="/workspace-select"
frontend-junior/src/routes/AppRoutes.jsx:197:            path="/profile"
frontend-junior/src/routes/AppRoutes.jsx:209:            path="/dashboard"
frontend-junior/src/routes/AppRoutes.jsx:221:            path="/companies"
frontend-junior/src/routes/AppRoutes.jsx:242:            path="/inventory/*"
frontend-junior/src/routes/AppRoutes.jsx:254:            path="/products"
frontend-junior/src/routes/AppRoutes.jsx:261:            path="/products/:companyId/:productId/formulas"
frontend-junior/src/routes/AppRoutes.jsx:268:            path="/operations"
frontend-junior/src/routes/AppRoutes.jsx:276:            path="/orders"
frontend-junior/src/routes/AppRoutes.jsx:282:            path="/quality"
frontend-junior/src/routes/AppRoutes.jsx:290:            path="/material-qc"
frontend-junior/src/routes/AppRoutes.jsx:298:            path="/qc"
frontend-junior/src/routes/AppRoutes.jsx:305:            path="/qc/view/:orderId"
frontend-junior/src/routes/AppRoutes.jsx:317:            path="/production"
frontend-junior/src/routes/AppRoutes.jsx:335:            path="/production/bmr"
frontend-junior/src/routes/AppRoutes.jsx:353:            path="/production/bmr/:orderId"
frontend-junior/src/routes/AppRoutes.jsx:372:            path="/records"
frontend-junior/src/routes/AppRoutes.jsx:391:            path="/bmr-records"
frontend-junior/src/routes/AppRoutes.jsx:397:            path="/dispatch"
frontend-junior/src/routes/AppRoutes.jsx:415:            path="/production/invoice/:orderId"
frontend-junior/src/routes/AppRoutes.jsx:433:            path="/invoices/new"
frontend-junior/src/routes/AppRoutes.jsx:451:            path="/invoices/view/:id"
frontend-junior/src/routes/AppRoutes.jsx:469:            path="/invoices/:id"
frontend-junior/src/routes/AppRoutes.jsx:487:            path="/invoices"
frontend-junior/src/routes/AppRoutes.jsx:499:            path="/customer-management"
frontend-junior/src/routes/AppRoutes.jsx:509:            path="/hrms"
frontend-junior/src/routes/AppRoutes.jsx:517:            path="/hrms/employees"
frontend-junior/src/routes/AppRoutes.jsx:534:            path="/hrms/attendance"
frontend-junior/src/routes/AppRoutes.jsx:542:            path="/hrms/leave"
frontend-junior/src/routes/AppRoutes.jsx:550:            path="/hrms/holidays"
frontend-junior/src/routes/AppRoutes.jsx:558:            path="/hrms/shifts"
frontend-junior/src/routes/AppRoutes.jsx:566:            path="/hrms/designations"
frontend-junior/src/routes/AppRoutes.jsx:582:            path="/hrms/designation"
frontend-junior/src/routes/AppRoutes.jsx:594:            path="/hrms/payroll"
frontend-junior/src/routes/AppRoutes.jsx:608:            path="/hrms/my-salary"
frontend-junior/src/routes/AppRoutes.jsx:624:            path="/hrms/salary-history"
frontend-junior/src/routes/AppRoutes.jsx:648:            path="/hrms/audit-log"
frontend-junior/src/routes/AppRoutes.jsx:669:            path="/hrms/reports"
frontend-junior/src/routes/AppRoutes.jsx:694:        path="*"
frontend-junior/src/features/inventory/Inventory.jsx:108:            : (activePath === '/inventory/products' || productFormulasMatch || activePath.startsWith('/inventory/products/'))
frontend-junior/src/features/inventory/Inventory.jsx:110:                : (activePath === '/inventory/materials' || materialDetailMatch || activePath.startsWith('/inventory/materials/'))
frontend-junior/src/features/inventory/Inventory.jsx:112:                    : (activePath === '/inventory/orders' || activePath.startsWith('/inventory/orders/'))
frontend-junior/src/features/inventory/Inventory.jsx:114:                        : (activePath === '/inventory/control-samples' || activePath.startsWith('/inventory/control-samples/'))
frontend-junior/src/features/inventory/Inventory.jsx:116:                                : (activePath === '/inventory/stock' || activePath.startsWith('/inventory/stock/'))
frontend-junior/src/features/inventory/Inventory.jsx:118:                            : (activePath === '/inventory/issue-return' || activePath.startsWith('/inventory/issue-return/'))
frontend-junior/src/features/inventory/Inventory.jsx:120:                                : (activePath === '/inventory/batch-planning' || activePath.startsWith('/inventory/batch-planning/'))
frontend-junior/src/features/inventory/Inventory.jsx:122:                                    : (activePath === '/inventory/suppliers' || activePath.startsWith('/inventory/suppliers/'))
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
~~~
## Frontend feature source index
~~~text
frontend-junior/src/features\audit\ActivityHistory.jsx
frontend-junior/src/features\auth\authService.js
frontend-junior/src/features\auth\Login.jsx
frontend-junior/src/features\auth\LoginBackground.jsx
frontend-junior/src/features\auth\PharmacyScene.jsx
frontend-junior/src/features\auth\shapes.jsx
frontend-junior/src/features\bmr\BmrPanel.jsx
frontend-junior/src/features\bmr\bmrService.js
frontend-junior/src/features\companies\Companies.jsx
frontend-junior/src/features\companies\companyService.js
frontend-junior/src/features\companies\tabs\CompaniesTab.jsx
frontend-junior/src/features\companies\tabs\DepartmentsTab.jsx
frontend-junior/src/features\companies\tabs\UserAccessTab.jsx
frontend-junior/src/features\companies\tabs\UserImportModal.jsx
frontend-junior/src/features\companies\usersApiService.js
frontend-junior/src/features\dashboard\charts.jsx
frontend-junior/src/features\dashboard\Dashboard.jsx
frontend-junior/src/features\dispatch\DispatchPage.jsx
frontend-junior/src/features\formulas\BmrBatchCardModal.jsx
frontend-junior/src/features\formulas\BmrRequisitionSlipModal.jsx
frontend-junior/src/features\formulas\FormulasPage.jsx
frontend-junior/src/features\formulas\formulasService.js
frontend-junior/src/features\formulas\IssueToProductionModal.jsx
frontend-junior/src/features\formulas\ProductBatchHistoryTab.jsx
frontend-junior/src/features\formulas\ProductionRawMaterialCalculator.jsx
frontend-junior/src/features\formulas\RequirementCalculator.jsx
frontend-junior/src/features\formulas\slips\DropsPmSlip.jsx
frontend-junior/src/features\formulas\slips\DropsRmSlip.jsx
frontend-junior/src/features\formulas\slips\DropsSlipHeader.jsx
frontend-junior/src/features\formulas\slips\MotherTinctureRmSlip.jsx
frontend-junior/src/features\formulas\slips\OilPmSlip.jsx
frontend-junior/src/features\formulas\slips\OilRmSlip.jsx
frontend-junior/src/features\formulas\slips\PlaceholderSlip.jsx
frontend-junior/src/features\formulas\slips\SyrupPmSlip.jsx
frontend-junior/src/features\formulas\slips\SyrupRmSlip.jsx
frontend-junior/src/features\formulas\slips\SyrupSlipHeader.jsx
frontend-junior/src/features\formulas\slips\TabletPmSlip.jsx
frontend-junior/src/features\formulas\slips\TabletRmSlip.jsx
frontend-junior/src/features\formulas\slips\TabletSlipHeader.jsx
frontend-junior/src/features\hrms\Attendance.jsx
frontend-junior/src/features\hrms\AuditLog.jsx
frontend-junior/src/features\hrms\Designations.jsx
frontend-junior/src/features\hrms\Employees.jsx
frontend-junior/src/features\hrms\Holidays.jsx
frontend-junior/src/features\hrms\HrDashboard.jsx
frontend-junior/src/features\hrms\HrReports.jsx
frontend-junior/src/features\hrms\hrService.js
frontend-junior/src/features\hrms\Leave.jsx
frontend-junior/src/features\hrms\MySalary.jsx
frontend-junior/src/features\hrms\Payroll.jsx
frontend-junior/src/features\hrms\payrollLocalService.js
frontend-junior/src/features\hrms\Shifts.jsx
frontend-junior/src/features\inventory\components\ConfirmDialog.jsx
frontend-junior/src/features\inventory\components\CsvImportModal.jsx
frontend-junior/src/features\inventory\components\MaterialModal.jsx
frontend-junior/src/features\inventory\components\Modal.jsx
frontend-junior/src/features\inventory\components\PurchaseOrderModal.jsx
frontend-junior/src/features\inventory\controlSamplesService.js
frontend-junior/src/features\inventory\finishedGoodsService.js
frontend-junior/src/features\inventory\Inventory.jsx
frontend-junior/src/features\inventory\inventoryService.js
frontend-junior/src/features\inventory\purchasingService.js
frontend-junior/src/features\inventory\qualityStatusService.js
frontend-junior/src/features\inventory\tabs\BatchPlanningPage.jsx
frontend-junior/src/features\inventory\tabs\CommonMaterialsTab.jsx
frontend-junior/src/features\inventory\tabs\CommonOrdersTab.jsx
frontend-junior/src/features\inventory\tabs\ControlSampleRegisterTab.jsx
frontend-junior/src/features\inventory\tabs\FormulaWorkspacePage.jsx
frontend-junior/src/features\inventory\tabs\IssueReturnTab.jsx
frontend-junior/src/features\inventory\tabs\LedgerTab.jsx
frontend-junior/src/features\inventory\tabs\MaterialRegisterPage.jsx
frontend-junior/src/features\inventory\tabs\MaterialsTab.jsx
frontend-junior/src/features\inventory\tabs\OverviewTab.jsx
frontend-junior/src/features\inventory\tabs\ProductsPage.jsx
frontend-junior/src/features\inventory\tabs\StockLedgerTab.jsx
frontend-junior/src/features\inventory\tabs\StockTab.jsx
frontend-junior/src/features\inventory\tabs\SuppliersPage.jsx
frontend-junior/src/features\invoice\Invoice.jsx
frontend-junior/src/features\invoice\invoiceService.js
frontend-junior/src/features\invoice\InvoiceViewPage.jsx
frontend-junior/src/features\manufacturing\BatchPlanSearchSelect.jsx
frontend-junior/src/features\manufacturing\batchPlansService.js
frontend-junior/src/features\manufacturing\materialRequisitionsService.js
frontend-junior/src/features\manufacturing\salesOrdersService.js
frontend-junior/src/features\operations\AsyncSearchSelect.jsx
frontend-junior/src/features\operations\batchPlansService.js
frontend-junior/src/features\operations\catalogLookupService.js
frontend-junior/src/features\operations\ConfirmDialog.jsx
frontend-junior/src/features\operations\CustomerFormModal.jsx
frontend-junior/src/features\operations\CustomerImportModal.jsx
frontend-junior/src/features\operations\CustomerManagement.jsx
frontend-junior/src/features\operations\CustomerSearchSelect.jsx
frontend-junior/src/features\operations\CustomersPanel.jsx
frontend-junior/src/features\operations\customersService.js
frontend-junior/src/features\operations\ImportProductsModal.jsx
frontend-junior/src/features\operations\ImportSalesOrdersModal.jsx
frontend-junior/src/features\operations\Operations.jsx
frontend-junior/src/features\operations\operationsService.js
frontend-junior/src/features\operations\Orders.jsx
frontend-junior/src/features\operations\ProductFormModal.jsx
frontend-junior/src/features\operations\productImportService.js
frontend-junior/src/features\operations\ProductsPanel.jsx
frontend-junior/src/features\operations\productsService.js
frontend-junior/src/features\operations\productTypesService.js
frontend-junior/src/features\operations\SalesOrderFormModal.jsx
frontend-junior/src/features\operations\SalesOrdersPanel.jsx
frontend-junior/src/features\operations\salesOrdersService.js
frontend-junior/src/features\operations\SalesOrdersTab.jsx
frontend-junior/src/features\operations\storePreparationService.js
frontend-junior/src/features\operations\unitsLookupService.js
frontend-junior/src/features\organizationSetup\OrganizationSetupPage.jsx
frontend-junior/src/features\organizationSetup\organizationSetupService.js
frontend-junior/src/features\organizationSetup\RolePermissionEditor.jsx
frontend-junior/src/features\organizationSetup\tabs\OrgCompaniesTab.jsx
frontend-junior/src/features\organizationSetup\tabs\OrgCompanyAccessTab.jsx
frontend-junior/src/features\organizationSetup\tabs\OrgConfirmationPolicyTab.jsx
frontend-junior/src/features\organizationSetup\tabs\OrgStoreAccessTab.jsx
frontend-junior/src/features\organizationSetup\tabs\OrgStoresTab.jsx
frontend-junior/src/features\organizationSetup\tabs\OrgUnitsTab.jsx
frontend-junior/src/features\production\bmrDbService.js
frontend-junior/src/features\production\BmrForm.jsx
frontend-junior/src/features\production\BmrManagementPage.jsx
frontend-junior/src/features\production\DropsBmrPages.jsx
frontend-junior/src/features\production\MotherTinctureBmrPages.jsx
frontend-junior/src/features\production\NoBmrScreen.jsx
frontend-junior/src/features\production\OilBmrPages.jsx
frontend-junior/src/features\production\Production.jsx
frontend-junior/src/features\production\productionApiService.js
frontend-junior/src/features\production\ProductionInvoice.jsx
frontend-junior/src/features\production\productionService.js
frontend-junior/src/features\production\SpecimenUpload.jsx
frontend-junior/src/features\production\SyrupBmrPages.jsx
frontend-junior/src/features\production\TabletBmrPages.jsx
frontend-junior/src/features\products\ImportProductsModal.jsx
frontend-junior/src/features\products\ProductFormModal.jsx
frontend-junior/src/features\products\Products.jsx
frontend-junior/src/features\products\productsService.js
frontend-junior/src/features\products\productTypesService.js
frontend-junior/src/features\profile\Profile.jsx
frontend-junior/src/features\profile\profileService.js
frontend-junior/src/features\qc\ComingSoonCoA.jsx
frontend-junior/src/features\qc\QcDropsView.jsx
frontend-junior/src/features\qc\QcList.jsx
frontend-junior/src/features\qc\QcMotherTinctureView.jsx
frontend-junior/src/features\qc\QcOilView.jsx
frontend-junior/src/features\qc\qcRegistry.jsx
frontend-junior/src/features\qc\qcSharedComponents.jsx
frontend-junior/src/features\qc\QcSyrupView.jsx
frontend-junior/src/features\qc\QcTabletView.jsx
frontend-junior/src/features\qc\QcViewPage.jsx
frontend-junior/src/features\quality\BmrDocumentTab.jsx
frontend-junior/src/features\quality\BmrUploadModal.jsx
frontend-junior/src/features\quality\BulkReleaseSlipEditor.jsx
frontend-junior/src/features\quality\CoaDocumentTab.jsx
frontend-junior/src/features\quality\CoaUploadModal.jsx
frontend-junior/src/features\quality\DocumentManagement.jsx
frontend-junior/src/features\quality\DocumentPreviewModal.jsx
frontend-junior/src/features\quality\documentsService.js
frontend-junior/src/features\quality\DocumentVersionsModal.jsx
frontend-junior/src/features\quality\MaterialQC.jsx
frontend-junior/src/features\quality\qaPipelineService.js
frontend-junior/src/features\quality\QcOrderSlipList.jsx
frontend-junior/src/features\quality\qcSlipService.js
frontend-junior/src/features\quality\Quality.jsx
frontend-junior/src/features\quality\qualityService.js
frontend-junior/src/features\quality\slips\Attachment6TransferSlip.jsx
frontend-junior/src/features\quality\slips\DropsBulkReleaseSlip.jsx
frontend-junior/src/features\quality\slips\DropsTestRequestBulkSlip.jsx
frontend-junior/src/features\quality\slips\MotherTinctureBulkReleaseSlip.jsx
frontend-junior/src/features\quality\slips\MotherTinctureTestRequestAfterFilterSlip.jsx
frontend-junior/src/features\quality\slips\MotherTinctureTestRequestBeforeFilterSlip.jsx
frontend-junior/src/features\quality\slips\OilBulkReleaseSlip.jsx
frontend-junior/src/features\quality\slips\OilTestRequestBulkSlip.jsx
frontend-junior/src/features\quality\slips\QcPlaceholderSlip.jsx
frontend-junior/src/features\quality\slips\QcSlipEditable.jsx
frontend-junior/src/features\quality\slips\SyrupBulkReleaseSlip.jsx
frontend-junior/src/features\quality\slips\SyrupTestRequestBulkSlip.jsx
frontend-junior/src/features\quality\slips\TabletBulkReleaseSlip.jsx
frontend-junior/src/features\quality\slips\TabletTestRequestBulkSlip.jsx
frontend-junior/src/features\quality\slips\TabletTestRequestFpSlip.jsx
frontend-junior/src/features\quality\TestRequestSlipEditor.jsx
frontend-junior/src/features\records\OrderDocumentViewerModal.jsx
frontend-junior/src/features\records\RecordsPage.jsx
frontend-junior/src/features\records\SavedRecordDocument.jsx
frontend-junior/src/features\store\GrnPrintButtons.jsx
frontend-junior/src/features\store\InwardStockModal.jsx
frontend-junior/src/features\store\IssueOutwardModal.jsx
frontend-junior/src/features\store\MaterialImportModal.jsx
frontend-junior/src/features\store\materialIssueService.js
frontend-junior/src/features\store\MaterialSearchSelect.jsx
frontend-junior/src/features\store\receivingService.js
frontend-junior/src/features\store\storeService.js
frontend-junior/src/features\suppliers\suppliersService.js
frontend-junior/src/features\workspace\WorkspaceSelection.jsx
~~~
## Existing tests and fixture commands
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
