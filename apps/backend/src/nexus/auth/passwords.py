from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

_hasher = PasswordHasher()


def hash_password(value: str) -> str:
    if not value or len(value) > 1024:
        raise ValueError("invalid password")
    return _hasher.hash(value)


def verify_password(encoded: str, value: str) -> bool:
    try:
        return _hasher.verify(encoded, value)
    except (VerifyMismatchError, ValueError):
        return False
