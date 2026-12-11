"""Layer 4 — data access: check that PostgreSQL answers."""
from django.db import connection


def ping_database() -> str:
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    return connection.vendor
