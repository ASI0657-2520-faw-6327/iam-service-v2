from dataclasses import dataclass


@dataclass
class ConfirmEmailCommand:
    user_email: str
    confirmation_code: str
