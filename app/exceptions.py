import logging
from functools import wraps

from fastapi.responses import JSONResponse

log = logging.getLogger("splitbill")


class NotFound(LookupError):
    """The requested group does not exist."""


class InvalidInput(ValueError):
    """The request body failed validation."""


def _error(status_code, detail):
    return JSONResponse(status_code=status_code, content={"detail": detail})


def swallow(fn):
    """Map our own errors to HTTP codes: NotFound -> 404, InvalidInput -> 400. Anything else is a logged 500."""

    @wraps(fn)
    def inner(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except NotFound:
            return _error(404, "not found")
        except InvalidInput as problem:
            return _error(400, f"invalid {problem}")
        except Exception:
            log.exception("unexpected error in %s", fn.__name__)
            return _error(500, "something broke")

    return inner
