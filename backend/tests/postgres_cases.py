from django.contrib.contenttypes.models import ContentType
from django.core.management import call_command
from django.db import connections
from django.test import TransactionTestCase


class SerializedPostgresTestCase(TransactionTestCase):
    """Restore migration fixtures into an empty database for concurrency tests."""

    serialized_rollback = True

    @classmethod
    def _fixture_setup(cls):
        for alias in cls._databases_names(include_mirrors=False):
            connection = connections[alias]
            if hasattr(connection, "_test_serialized_contents") and ContentType.objects.using(alias).exists():
                # Previous transaction tests can recreate content types and
                # permissions through post_migrate. Deserialization expects
                # an empty database and cannot insert those rows twice.
                call_command("flush", database=alias, interactive=False, verbosity=0, inhibit_post_migrate=True)
        super()._fixture_setup()
