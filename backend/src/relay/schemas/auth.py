from uuid import UUID
from pydantic import BaseModel, EmailStr, Field, ConfigDict

class RegisterRequest(BaseModel):
    email: EmailStr
    name: str
    username: str
    password: str = Field(
        min_length=8,
        max_length=72,
        description="Password must be between 8 and 72 characters",
    )

class LoginRequest(BaseModel):
    identifier: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserResponse(BaseModel):
    id: UUID
    name: str
    username: str
    email: EmailStr
    is_active: bool

    model_config = ConfigDict(from_attributes=True)

class AuthResponse(BaseModel):
    user: UserResponse
    tokens: TokenResponse

class WebSocketTicketResponse(BaseModel):
    ticket: str
    expires_in: int = 60

class VerifyEmailRequest(BaseModel):
    token: str
