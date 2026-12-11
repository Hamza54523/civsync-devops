"""
Load the DEMO configuration for Rawalpindi (WBS 5.2): departments, 5 categories with
subcategories, 3 service areas and responsibility rules.

Run:  python manage.py seed_demo_config
Safe to run more than once (updates instead of duplicating).

IMPORTANT — these are DEMO ASSUMPTIONS for testing and the viva, not verified facts:
- which department handles which category in each area must be confirmed with the
  departments / supervisor before it is described as real in the report;
- service areas are named after the three local bodies; boundaries are not mapped.
"""
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction

from catalog.data.models import Category, Department, ResponsibilityRule, ServiceArea, Subcategory
from catalog.domain import ResponsibilityType as R

CATEGORIES = {
    "Garbage and waste": ("Uncollected garbage, overflowing bins, waste dumped in public places.",
                          ["Garbage not collected", "Overflowing bin", "Illegal dumping"]),
    "Drainage and sewerage": ("Blocked drains, overflowing sewers, open manholes.",
                              ["Blocked drain", "Sewer overflow", "Open or broken manhole"]),
    "Water supply": ("No water, low pressure, leaking pipes, dirty water.",
                     ["No water supply", "Leaking pipe", "Dirty water"]),
    "Road damage": ("Potholes, broken roads and damaged footpaths.",
                    ["Pothole", "Broken road surface", "Damaged footpath"]),
    "Streetlights": ("Streetlights that are off, flickering or damaged.",
                     ["Streetlight not working", "Damaged pole"]),
}

AREAS = {
    "MCR": ("Municipal Corporation Rawalpindi area", "Areas under the Municipal Corporation Rawalpindi (demo)."),
    "RCB": ("Rawalpindi Cantonment", "Areas under the Rawalpindi Cantonment Board (demo)."),
    "CCB": ("Chaklala Cantonment", "Areas under the Chaklala Cantonment Board (demo)."),
}

# (category, area, department, primary/supporting, note)
RULES = [
    ("Garbage and waste", "MCR", "RWMC", R.PRIMARY, "Waste collection"),
    ("Drainage and sewerage", "MCR", "WASA", R.PRIMARY, "Drain and sewer repair"),
    ("Drainage and sewerage", "MCR", "RWMC", R.SUPPORTING, "Removes waste blocking the drain"),
    ("Water supply", "MCR", "WASA", R.PRIMARY, ""),
    ("Road damage", "MCR", "MCR", R.PRIMARY, ""),
    ("Streetlights", "MCR", "MCR", R.PRIMARY, ""),
] + [(cat, area, area, R.PRIMARY, "Cantonment board services") for area in ("RCB", "CCB") for cat in CATEGORIES]


class Command(BaseCommand):
    help = "Create or update the demo configuration (departments, categories, areas, responsibility rules)."

    @transaction.atomic
    def handle(self, *args, **options):
        call_command("seed_departments", stdout=self.stdout)
        depts = {d.short_name: d for d in Department.objects.all()}

        cats = {}
        for name, (description, subs) in CATEGORIES.items():
            cat, _ = Category.objects.update_or_create(name=name, defaults={"description": description})
            cats[name] = cat
            for sub in subs:
                Subcategory.objects.update_or_create(category=cat, name=sub)
        areas = {}
        for key, (name, description) in AREAS.items():
            areas[key], _ = ServiceArea.objects.update_or_create(name=name, defaults={"description": description})
        for cat, area, dept, kind, note in RULES:
            ResponsibilityRule.objects.update_or_create(
                category=cats[cat], service_area=areas[area], department=depts[dept],
                defaults={"responsibility": kind, "notes": note, "is_active": True})

        self.stdout.write(self.style.SUCCESS(
            f"Demo configuration ready: {len(CATEGORIES)} categories, {Subcategory.objects.count()} subcategories, "
            f"{len(AREAS)} service areas, {len(RULES)} responsibility rules."))
        self.stdout.write(self.style.WARNING("These responsibilities are DEMO ASSUMPTIONS - verify before calling them real."))
