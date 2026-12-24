import sys
import warnings
from getpass import GetPassWarning, getpass

from pydantic import SecretStr, ValidationError
from sqlalchemy.exc import SQLAlchemyError

from .accounts import AccountError, bootstrap_admin
from .database import make_engine
from .schemas import NewAccount


def main() -> int:
    if not sys.stdin.isatty():
        print("An interactive terminal is required.", file=sys.stderr)
        return 1
    engine = make_engine()
    try:
        username = input("Admin username: ")
        email = input("Admin email: ")
        with warnings.catch_warnings():
            warnings.simplefilter("error", GetPassWarning)
            password = SecretStr(getpass("Password (15–128 characters): "))
            if password != SecretStr(getpass("Confirm password: ")):
                raise AccountError("Passwords do not match.")
        bootstrap_admin(
            engine, NewAccount(username=username, email=email, password=password)
        )
        print("First administrator created.")
        return 0
    except AccountError as exc:
        print(str(exc), file=sys.stderr)
    except ValidationError:
        print("Invalid username, email or password length.", file=sys.stderr)
    except (EOFError, KeyboardInterrupt, GetPassWarning):
        print("Secure input cancelled or unavailable.", file=sys.stderr)
    except SQLAlchemyError:
        print("Database unavailable. Check the path and migrations.", file=sys.stderr)
    finally:
        engine.dispose()
    return 1


if __name__ == "__main__":
    sys.exit(main())
