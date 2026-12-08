from datetime import date, datetime, timezone
from unittest.mock import patch

from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apps.audit.models import AuditLog
from apps.quality.models import ControlSample
from tests.test_batch_quality import grant, make_company, make_superuser, make_user


@override_settings(BUSINESS_TIME_ZONE="Asia/Kolkata")
class RetentionSampleTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.company = make_company()
        cls.user = make_user()
        grant(
            make_superuser(), cls.user, cls.company,
            "control_samples.view", "control_samples.create", "control_samples.edit", "control_samples.dispose",
        )

    def setUp(self):
        self.client = APIClient()
        self.client.force_authenticate(self.user)
        self.url = f"/api/v1/companies/{self.company.id}/control-samples/"

    def make_sample(self, batch_no, expiry=None, sample_type=ControlSample.SampleType.RETENTION):
        return ControlSample.objects.create(
            company=self.company,
            created_by=self.user,
            batch_no=batch_no,
            product_name="Sample product",
            sample_qty=2,
            exp_date=expiry,
            sample_type=sample_type,
        )

    def test_saved_retention_filter_preserves_qc_records(self):
        retention = self.make_sample("RET-001")
        testing = self.make_sample("QC-001", sample_type=ControlSample.SampleType.QC_TESTING)

        response = self.client.get(self.url, {"sample_type": "RETENTION"})

        self.assertEqual(response.status_code, 200, response.content)
        self.assertEqual(response.json()["count"], 1)
        self.assertEqual(response.json()["results"][0]["id"], retention.id)
        self.assertTrue(ControlSample.objects.filter(pk=testing.id).exists())

    def test_new_retention_sample_requires_a_valid_expiry(self):
        payload = {"batch_no": "RET-002", "product_name": "Sample product", "sample_qty": "2"}
        missing = self.client.post(self.url, payload, format="json")
        invalid = self.client.post(
            self.url, {**payload, "mfg_date": "2026-12-08", "exp_date": "2026-12-07"}, format="json"
        )
        saved = self.client.post(self.url, {**payload, "exp_date": "2027-12-08"}, format="json")

        for response in (missing, invalid):
            self.assertEqual(response.status_code, 400, response.content)
            self.assertIn("exp_date", response.json())
        self.assertEqual(saved.status_code, 201, saved.content)

    def test_expiry_day_cannot_be_discarded_but_following_business_day_can(self):
        sample = self.make_sample("RET-003", date(2026, 12, 8))
        url = f"{self.url}{sample.id}/dispose/"
        payload = {"remarks": "Disposal recorded in the register."}

        with patch("django.utils.timezone.now", return_value=datetime(2026, 12, 8, 18, 29, tzinfo=timezone.utc)):
            self.assertEqual(self.client.get(f"{self.url}{sample.id}/").json()["status"], "ACTIVE")
            self.assertEqual(self.client.post(url, payload, format="json").status_code, 400)
        with patch("django.utils.timezone.now", return_value=datetime(2026, 12, 8, 18, 30, tzinfo=timezone.utc)):
            response = self.client.get(self.url, {"sample_type": "RETENTION", "status": "DUE_DISPOSAL"})
            self.assertEqual(response.json()["results"][0]["id"], sample.id)
            discarded = self.client.post(url, payload, format="json")
            self.assertEqual(discarded.status_code, 200, discarded.content)
            self.assertEqual(self.client.post(url, payload, format="json").status_code, 200)

        sample.refresh_from_db()
        self.assertEqual(sample.status, ControlSample.Status.DISPOSED)
        self.assertEqual(sample.disposed_by_id, self.user.id)
        self.assertEqual(sample.disposal_remarks, payload["remarks"])
        self.assertEqual(AuditLog.objects.filter(action="control_sample.disposed", target_id=sample.id).count(), 1)

    def test_sample_without_expiry_cannot_be_discarded_or_deleted(self):
        sample = self.make_sample("RET-004")
        url = f"{self.url}{sample.id}/"

        self.assertEqual(self.client.post(f"{url}dispose/", {}, format="json").status_code, 400)
        self.assertEqual(self.client.delete(url).status_code, 400)
        self.assertEqual(self.client.patch(url, {"sample_type": "QC_TESTING"}, format="json").status_code, 400)
        sample.refresh_from_db()
        self.assertEqual(sample.status, ControlSample.Status.ACTIVE)
        self.assertEqual(sample.sample_type, ControlSample.SampleType.RETENTION)
