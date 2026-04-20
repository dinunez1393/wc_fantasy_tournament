#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys


def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'wc_fantasy_tournament.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()

# TODO: Create the 'Play' page: As dropdown for each phase -- links to every match for stats
# TODO: Create the 'Results' page: As a table: points, guessed scores, guessed games, total games guessed -- links to every player to see their past match predictions
# TODO: In the welcome page (home) when user is logged in - show match for the day, first 3 places(with anchor tags for slug), and prize money
