from datetime import date

from django.core.management.base import BaseCommand, CommandError
from apps.bmr import live_tally
from apps.bmr.tally_sales import Blocked


class Command(BaseCommand):
    help = "Read-only verification of the configured local Tally company and voucher exports."

    def add_arguments(self, parser):
        parser.add_argument("--company", default="CMHP PRIVATE LIMITED")
        parser.add_argument("--date", default=date.today().isoformat())

    def handle(self, *args, **options):
        try:
            day = date.fromisoformat(options["date"])
            info = live_tally.verify_company(options["company"])
            self.stdout.write(f"Verified company: {info['Name']}")
            self.stdout.write(f"Ledgers: {len(live_tally.ledger_catalog(info['Name']))}")
            for kind in ("Sales", "Purchase"):
                rows = live_tally.voucher_report(info["Name"], kind, day, day)
                self.stdout.write(f"{kind} vouchers on {day}: {len(rows)}")
        except (Blocked, ValueError) as exc:
            raise CommandError(f"Read-only verification failed: {exc}") from exc
