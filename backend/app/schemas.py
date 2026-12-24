from datetime import datetime
from typing import Literal

from email_validator import EmailNotValidError, validate_email
from pydantic import BaseModel, ConfigDict, Field, SecretStr, field_validator


def normalize_email(value: str) -> str:
    try:
        return validate_email(
            value.strip(), check_deliverability=False, test_environment=True
        ).normalized.lower()
    except EmailNotValidError:
        raise ValueError("Invalid email address") from None


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True, frozen=True)


class Identity(Input):
    username: str = Field(pattern=r"^[A-Za-z0-9_]{3,24}$")
    email: str
    phone_number: str | None = Field(default=None, pattern=r"^\+?[0-9]{7,15}$")

    _normalize = field_validator("email")(normalize_email)


class NewAccount(Identity):
    password: SecretStr = Field(min_length=15, max_length=128, exclude=True, repr=False)


class Profile(BaseModel):
    user_id: int
    username: str
    email: str
    phone_number: str | None
    role: str
    status: str
    plan: str


class Login(Input):
    identifier: str = Field(min_length=1, max_length=254)
    password: SecretStr = Field(min_length=1, max_length=128, repr=False)


class Completion(Input):
    token: SecretStr = Field(min_length=1, max_length=128, repr=False)
    password: SecretStr = Field(min_length=15, max_length=128, repr=False)


class Edit(Input):
    plan_id: int | None = Field(default=None, strict=True, gt=0)
    status: Literal["active", "suspended"] | None = None


class Message(BaseModel):
    message: str


class Error(BaseModel):
    detail: str


class Link(BaseModel):
    user_id: int
    link: str


class Game(BaseModel):
    title: str
    playable: bool


class PlanView(BaseModel):
    plan_id: int
    plan_name: str
    description: str
    is_active: bool


class Activity(BaseModel):
    username: str
    login_at: datetime
    last_activity_at: datetime
    expires_at: datetime
    logout_at: datetime | None
    ended_at: datetime | None
    end_reason: str | None
    duration_seconds: int


class Audit(BaseModel):
    admin_id: int
    target_user_id: int | None
    action: str
    created_at: datetime


class Page[T](BaseModel):
    items: list[T]
    total: int


class SessionProfile(Profile):
    remaining_ms: int = Field(
        ge=0, description="Milliseconds until idle or absolute expiry"
    )
