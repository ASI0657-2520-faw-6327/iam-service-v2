from dataclasses import dataclass

@dataclass(frozen=True)
class PasswordHash:
    value: str

    def __post_init__(self):
        if not self.value:
            raise ValueError('PasswordHash no puede estar vacio')
