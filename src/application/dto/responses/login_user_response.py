from dataclasses import dataclass


@dataclass
class LoginUserResponse:
    user_id: str
    access_token: str
    refresh_token: str
