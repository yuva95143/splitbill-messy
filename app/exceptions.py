from functools import wraps

from fastapi.responses import JSONResponse


def _error(status_code, detail):
    return JSONResponse(status_code=status_code, content={"detail": detail})


def swallow(fn):
    """Map expected errors to HTTP codes: missing -> 404, invalid input -> 400, anything else -> 500."""

    @wraps(fn)
    def inner(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except LookupError:
            return _error(404, "not found")
        except ValueError as problem:
            return _error(400, f"invalid {problem}")
        except Exception:
            return _error(500, "something broke")

    return inner
