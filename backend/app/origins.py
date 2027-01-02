from typing import Annotated
from urllib.parse import urlsplit

from fastapi import Header, HTTPException, Request, status

from app.config import get_settings

SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}


def reject_cross_origin(
    request: Request, origin: Annotated[str | None, Header(include_in_schema=False)] = None
) -> None:
    """Stop other websites from changing data with a visitor's session cookie.

    Browsers send Origin with every cross-origin request that changes data, and pages cannot
    fake it. Clients that are not browsers may leave it out; they hold no one else's cookie.
    """
    if request.method in SAFE_METHODS or origin is None:
        return
    if origin == get_settings().frontend_origin.rstrip("/"):
        return
    # The API's own address: the same site in production, or /docs in development.
    if urlsplit(origin).netloc == request.headers.get("host"):
        return
    raise HTTPException(status.HTTP_403_FORBIDDEN, "Requests from this site are not allowed.")
