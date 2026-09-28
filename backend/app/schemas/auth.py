import re

from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator


def _normalise_phone_number(value: str) -> str:
    """Accept familiar formatting but persist one consistent phone value."""
    cleaned = re.sub(r"[\s().-]", "", value)
    if not re.fullmatch(r"\+?[1-9]\d{7,14}", cleaned):
        raise ValueError("Enter a valid phone number with 8 to 15 digits.")
    return cleaned


class RegisterRequest(BaseModel):
    first_name: str = Field(..., min_length=2, max_length=50)
    last_name: str = Field(..., min_length=2, max_length=50)

    email: EmailStr

    password: str = Field(
        ...,
        min_length=8,
        max_length=128
    )

    phone_number: str = Field(..., min_length=8, max_length=25)
    address: str = Field(..., min_length=5, max_length=500)
    address_place_id: str = Field(..., min_length=3, max_length=255)

    @field_validator("phone_number")
    @classmethod
    def validate_phone_number(cls, value: str) -> str:
        return _normalise_phone_number(value)

    @field_validator("first_name", "last_name")
    @classmethod
    def validate_name_part(cls, value: str) -> str:
        cleaned = value.strip()
        if not re.fullmatch(r"[A-Za-z]+(?:[ '-][A-Za-z]+)*", cleaned):
            raise ValueError("Names can contain letters, spaces, apostrophes, and hyphens only.")
        return cleaned

    @field_validator("address", "address_place_id")
    @classmethod
    def require_selected_address(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Choose an address from the suggestions.")
        return value


class LoginRequest(BaseModel):

    email: EmailStr

    password: str


class RefreshTokenRequest(BaseModel):
    """Refreshes an expired short-lived access token."""

    refresh_token: str = Field(..., min_length=20, max_length=500)


class ProfileUpdateRequest(BaseModel):
    """Editable fields for the signed-in user's profile."""

    full_name: str = Field(..., min_length=3, max_length=100)
    email: EmailStr
    organization: str | None = Field(default=None, max_length=150)
    job_title: str | None = Field(default=None, max_length=100)
    phone_number: str | None = Field(default=None, max_length=25)
    address: str | None = Field(default=None, max_length=500)
    address_place_id: str | None = Field(default=None, max_length=255)

    @field_validator("phone_number")
    @classmethod
    def validate_optional_phone_number(cls, value: str | None) -> str | None:
        return _normalise_phone_number(value) if value else None

    @field_validator("address", "address_place_id")
    @classmethod
    def clean_optional_address(cls, value: str | None) -> str | None:
        return value.strip() if value else None

    @model_validator(mode="after")
    def require_complete_selected_address(self):
        if bool(self.address) != bool(self.address_place_id):
            raise ValueError("Choose an address from the suggestions.")
        return self



class ForgotPasswordRequest(BaseModel):

    email: EmailStr


class EmailVerificationRequest(BaseModel):
    email: EmailStr
    code: str = Field(..., min_length=6, max_length=6, pattern=r"^\d{6}$")


class ResendVerificationRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):

    token: str = Field(
        ...,
        min_length=20,
        description="Single-use password reset token"
    )

    new_password: str = Field(
        ...,
        min_length=8,
        max_length=128,
        description="New Password"
    )



class TokenResponse(BaseModel):

    access_token: str

    token_type: str = "Bearer"


class UserResponse(BaseModel):

    id: int

    full_name: str

    email: EmailStr

    role: str

    is_verified: bool

    class Config:
        from_attributes = True
        
# ==========================
# Generic Response
# ==========================

class MessageResponse(BaseModel):

    success: bool

    message: str
