"""
Load the demo departments (Rawalpindi).

Run:  python manage.py seed_departments
Safe to run more than once: existing departments are updated, not duplicated.

Helplines are only filled in where a public number was verified
(see the supervisor-tasks doc, Improvement 3). Blank means "not verified yet".
"""
from django.core.management.base import BaseCommand

from catalog.data.models import Department

DEPARTMENTS = [
    {"name": "Water and Sanitation Agency Rawalpindi", "short_name": "WASA", "helpline": "1334",
     "website": "https://pitb.gov.pk/wasa"},
    {"name": "Rawalpindi Waste Management Company", "short_name": "RWMC", "helpline": "1139", "website": ""},
    {"name": "Municipal Corporation Rawalpindi", "short_name": "MCR", "helpline": "", "website": ""},
    {"name": "Rawalpindi Cantonment Board", "short_name": "RCB", "helpline": "", "website": ""},
    {"name": "Chaklala Cantonment Board", "short_name": "CCB", "helpline": "", "website": ""},
]


class Command(BaseCommand):
    help = "Create or update the demo departments."

    def handle(self, *args, **options):
        for data in DEPARTMENTS:
            dept, created = Department.objects.update_or_create(name=data["name"], defaults=data)
            self.stdout.write(f"{'Created' if created else 'Updated'}: {dept}")
        self.stdout.write(self.style.SUCCESS(f"{len(DEPARTMENTS)} departments ready."))
