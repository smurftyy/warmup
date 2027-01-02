"""Password hashing with Argon2id. Never log or store the passwords themselves."""

from threading import BoundedSemaphore

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

# OWASP's minimum settings, chosen because hosts for small apps have little memory.
# To strengthen them, change them here: verify_password reports hashes that need an upgrade.
_hasher = PasswordHasher(time_cost=2, memory_cost=19 * 1024, parallelism=1)

# Each hash uses 19 MiB, so a burst of logins must not run them all at once.
_slots = BoundedSemaphore(4)


def hash_password(password: str) -> str:
    with _slots:
        return _hasher.hash(password)


# Checked when there is no real hash, so that the response takes just as long.
_DUMMY_HASH = hash_password("no account has this password")


def verify_password(password_hash: str | None, password: str) -> bool:
    """Check a password. A missing account or an account without a password is a mismatch."""
    with _slots:
        try:
            _hasher.verify(password_hash or _DUMMY_HASH, password)
        except VerifyMismatchError:
            return False
    return password_hash is not None


def needs_rehash(password_hash: str) -> bool:
    return _hasher.check_needs_rehash(password_hash)
