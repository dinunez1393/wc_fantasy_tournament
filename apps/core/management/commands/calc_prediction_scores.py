from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from apps.core.services.calculations import calculate_prediction_scores


class Command(BaseCommand):
    help = "Calculate users score per match prediction."

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Run the prediction score calculation without saving any database changes."
        )

    def handle(self, *args, **options):
        dry_run = options["dry_run"]

        try:
            with transaction.atomic():
                calculate_prediction_scores()

                if dry_run:
                    transaction.set_rollback(True)
                    self.stdout.write(self.style.WARNING("Dry run completed. No prediction scores were saved."))
                    return

            self.stdout.write(self.style.SUCCESS("Successfully calculated users score per match prediction."))
        except Exception as exc:
            message = f"Failed to calculate users score per match prediction: {exc}"
            self.stderr.write(self.style.ERROR(message))
            raise CommandError(message) from exc


# Running commands:
# python manage.py calc_prediction_scores --help
# python manage.py calc_prediction_scores --dry-run
# python manage.py calc_prediction_scores --dry-run --help
# python manage.py calc_prediction_scores
