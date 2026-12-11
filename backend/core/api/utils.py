"""Layer 2 helpers shared by all modules."""


def client_ip(request) -> str:
    # Behind a proxy in production, configure the proxy to set REMOTE_ADDR correctly.
    return request.META.get("REMOTE_ADDR", "")
