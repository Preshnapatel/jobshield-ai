import time

_last_request: dict[str, float] = {}
_request_count = 0
_COOLDOWN = 10.0
_CLEANUP_EVERY = 100


def check_rate_limit(client_id: str) -> bool:
    """Return True if the client is allowed to make a request."""
    last = _last_request.get(client_id, 0.0)
    return (time.time() - last) >= _COOLDOWN


def update_rate_limit(client_id: str) -> None:
    """Record the current request timestamp for this client."""
    global _request_count
    _last_request[client_id] = time.time()
    _request_count += 1
    if _request_count >= _CLEANUP_EVERY:
        _cleanup()
        _request_count = 0


def _cleanup() -> None:
    """Remove entries older than 60 seconds to prevent memory growth."""
    cutoff = time.time() - 60.0
    stale = [k for k, v in _last_request.items() if v < cutoff]
    for k in stale:
        del _last_request[k]
