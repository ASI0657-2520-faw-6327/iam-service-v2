from dataclasses import dataclass


@dataclass
class ConfirmEmailCommand:
    user_id: str
    confirmation_code: str
