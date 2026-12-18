import os
import time

from django.http import HttpResponse
from prometheus_client import (
    Counter,
    Histogram,
    CollectorRegistry,
    REGISTRY,
    CONTENT_TYPE_LATEST,
    generate_latest,
    multiprocess,
)

REQUESTS = Counter(
    "civsync_http_requests_total",
    "Total HTTP requests",
    ["method", "route", "status"],
)

LATENCY = Histogram(
    "civsync_http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "route"],
)

class RequestMetricsMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path_info == "/metrics":
            return self.get_response(request)

        start = time.perf_counter()
        status = 500

        method = request.method
        if method not in {
            "GET", "POST", "PUT", "PATCH",
            "DELETE", "HEAD", "OPTIONS"
        }:
            method = "OTHER"

        try:
            response = self.get_response(request)
            status = response.status_code
            return response
        finally:
            match = request.resolver_match
            route = match.route if match else "unmatched"

            REQUESTS.labels(method, route, str(status)).inc()
            LATENCY.labels(method, route).observe(
                time.perf_counter() - start
            )


def metrics_view(request):
    if os.environ.get("PROMETHEUS_MULTIPROC_DIR"):
        registry = CollectorRegistry()
        multiprocess.MultiProcessCollector(registry)
    else:
        registry = REGISTRY

    return HttpResponse(
        generate_latest(registry),
        content_type=CONTENT_TYPE_LATEST,
    )
