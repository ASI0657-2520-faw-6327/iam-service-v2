from dataclasses import dataclass


@dataclass
class RegisterUserCommand:
    email: str
    raw_password: str

