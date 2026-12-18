from pydantic import BaseModel, Field, ConfigDict, field_validator, model_validator

class UserProfileUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    username: str | None = Field(default=None, min_length=3, max_length=30)

    @field_validator("name", "username")
    @classmethod
    def normalize_fields(cls, value: str | None) -> str | None:
        if value is None:
            return None

        value = value.strip()

        if not value:
            raise ValueError("Field cannot be empty.")

        if value == "":
            raise ValueError("Field cannot be empty.")

        return value

    @field_validator("username")
    @classmethod
    def normalize_username(cls, value: str | None) -> str | None:
        return value.lower() if value is not None else None

    @model_validator(mode="after")
    def validate_update(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided.")

        return self


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str = Field(
        min_length=8,
        max_length=72,
        description="Password must be between 8 and 72 characters.",
    )


class DeleteAccountRequest(BaseModel):
    password: str
