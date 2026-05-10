from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from apps.core.services.calculations import calculate_users_score


class Command(BaseCommand):
    help = "Calculate the sum of total points for each user based on their prediction scores."

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Run the user points summation without saving any database changes."
        )

    def handle(self, *args, **options):
        dry_run = options["dry_run"]

        try:
            with transaction.atomic():
                calculate_users_score()

                if dry_run:
                    transaction.set_rollback(True)
                    self.stdout.write(self.style.WARNING("Dry run completed. No user points summation were saved."))
                    return

            self.stdout.write(self.style.SUCCESS("Successfully calculated summation of users points."))
        except Exception as exc:
            message = f"Failed to calculate summation for users points: {exc}"
            self.stderr.write(self.style.ERROR(message))
            raise CommandError(message) from exc


# Running commands:
# python manage.py calculate_users_score --help
# python manage.py calculate_users_score --dry-run
# python manage.py calculate_users_score --dry-run --help
# python manage.py calculate_users_score
