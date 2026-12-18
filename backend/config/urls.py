"""
URL map. Each module publishes its endpoints from its own api/urls.py (Layer 2).
Uploaded media is deliberately NOT served here: evidence photos go through permission checks.
"""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),          # Django's own admin site (setup/debugging)
    path("api/", include("core.api.urls")),
    path("api/", include("accounts.api.urls")),   # WBS 5.1 Authentication
    path("api/", include("catalog.api.urls")),    # WBS 5.2 Configuration
    path("api/", include("reports.api.urls")),    # WBS 5.3 Citizen reporting
]

from core.metrics import metrics_view

urlpatterns += [
    path("metrics", metrics_view),
]
