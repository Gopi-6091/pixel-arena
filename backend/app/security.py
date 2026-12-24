from argon2 import PasswordHasher, Type
from argon2.exceptions import InvalidHashError, VerificationError
from pydantic import SecretStr

_hasher = PasswordHasher(type=Type.ID)


def hash_password(password: SecretStr) -> str:
    return _hasher.hash(password.get_secret_value())


def verify_password(encoded: str | None, password: SecretStr) -> bool:
    if not encoded or not encoded.startswith("$argon2id$"):
        return False
    try:
        return _hasher.verify(encoded, password.get_secret_value())
    except (InvalidHashError, VerificationError):
        return False
