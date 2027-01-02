"""Limits on failed logins, per account and per IP address.

Attempts are kept in PostgreSQL so the limits survive a restart and hold across workers.
"""

from datetime import timedelta
from ipaddress import IPv6Address, ip_address, ip_network

from fastapi import HTTPException, status
from sqlalchemy import ColumnElement, delete, func, select
from sqlalchemy.orm import Session

from app.models import LoginAttempt

WINDOW = timedelta(minutes=15)
MAX_PER_ACCOUNT = 10
MAX_PER_IP = 50  # Higher, because people on one network can share an address.


def record_attempt(db: Session, email: str, client_host: str) -> None:
    """Count this login as failed, or raise a 429 if there have been too many.

    Saving the attempt before the password is checked means that requests sent at the same
    time cannot all slip under the limit. Call clear_attempts when the login succeeds.
    """
    attempt = LoginAttempt(email=email, ip=_ip_key(client_host))
    db.execute(delete(LoginAttempt).where(LoginAttempt.created_at <= func.now() - WINDOW))
    db.add(attempt)
    db.commit()

    per_account = _count(db, LoginAttempt.email == attempt.email)
    per_ip = _count(db, LoginAttempt.ip == attempt.ip)
    if per_account > MAX_PER_ACCOUNT or per_ip > MAX_PER_IP:
        # Refused attempts do not count, so retrying does not extend the wait.
        db.delete(attempt)
        db.commit()
        raise HTTPException(
            status.HTTP_429_TOO_MANY_REQUESTS,
            "Too many failed logins. Try again in 15 minutes.",
            headers={"Retry-After": str(int(WINDOW.total_seconds()))},
        )


def clear_attempts(db: Session, email: str) -> None:
    """Forget an account's failed logins after a successful one. The caller commits."""
    db.execute(delete(LoginAttempt).where(LoginAttempt.email == email))


def _count(db: Session, condition: ColumnElement[bool]) -> int:
    return db.scalar(select(func.count()).select_from(LoginAttempt).where(condition)) or 0


def _ip_key(host: str) -> str:
    """One IPv6 customer usually controls a whole /64, so count that as one address."""
    try:
        address = ip_address(host)
    except ValueError:
        return host
    if isinstance(address, IPv6Address):
        if address.ipv4_mapped:
            return str(address.ipv4_mapped)
        return str(ip_network((address.packed, 64), strict=False))
    return str(address)
