from dataclasses import dataclass

@dataclass(frozen=True)
class EmailAddress:
    value: str

    def __post_init__(self) -> None:
        if '@' not in self.value:
            raise ValueError('EmailAddress debe contener @')
