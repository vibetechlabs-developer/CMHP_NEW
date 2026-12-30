from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom user model. Authentication identifier is username for now;
    company membership and company-scoped permissions are deliberately
    out of scope for this model and will be added as related models in
    a later task.
    """

    class EmploymentStatus(models.TextChoices):
        ACTIVE = "active", "Active"
        PROBATION = "probation", "Probation"
        NOTICE = "notice", "Notice period"
        RESIGNED = "resigned", "Resigned"
        TERMINATED = "terminated", "Terminated"

    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        GENERAL_MANAGER = "GENERAL_MANAGER", "General Manager"
        STORE_MANAGER = "STORE_MANAGER", "Store Manager"
        QA = "QA", "QA"
        QC = "QC", "QC"
        PRODUCTION = "PRODUCTION", "Production"
        HR = "HR", "HR"

    email = models.EmailField("email address", unique=True, blank=False)
    phone = models.CharField(max_length=30, blank=True, default="")
    employee_id = models.CharField(max_length=50, blank=True, default="")
    department = models.CharField(max_length=100, blank=True, default="")
    designation = models.CharField(max_length=100, blank=True, default="")
    joining_date = models.DateField(null=True, blank=True)
    employment_status = models.CharField(
        max_length=20,
        choices=EmploymentStatus.choices,
        default=EmploymentStatus.ACTIVE,
    )
    shift = models.CharField(max_length=50, blank=True, default="")
    common_inventory_access = models.BooleanField(default=False)
    role = models.CharField(
        max_length=32,
        choices=Role.choices,
        blank=True,
        default="",
    )
    page_access_configured = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    REQUIRED_FIELDS = ["email"]

    def __str__(self):
        return self.username
