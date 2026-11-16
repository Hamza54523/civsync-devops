"""
Catalog (configuration) module.

Only the Department model exists so far, because the authentication module
needs it: every Department Officer must belong to exactly one department.
Categories, service areas and responsibility rules are added in WBS 5.2.
"""
from django.db import models
from django.db.models.functions import Lower


class Department(models.Model):
    name = models.CharField(max_length=120)
    short_name = models.CharField(max_length=20, blank=True)
    helpline = models.CharField(max_length=30, blank=True)   # official public number, if verified
    website = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(Lower("name"), name="unique_department_name_ci"),
        ]

    def __str__(self):
        return self.short_name or self.name
