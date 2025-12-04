from typing import Literal
from pydantic import BaseModel, EmailStr

class RegisterUserRequest(BaseModel):
    email: EmailStr
    password: str


class RegisterUserResponse(BaseModel):
    user_id: str


class ConfirmEmailRequest(BaseModel):
    email: EmailStr
    confirmation_code: str


class ConfirmEmailResponse(BaseModel):
    email: EmailStr
    confirmed: bool


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str

class AssignRoleRequest(BaseModel):
    role: Literal["DRIVER", "STUDENT"]  # validamos a nivel API


class AssignRoleResponse(BaseModel):
    user_id: str
    role: str
