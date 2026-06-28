from dataclasses import dataclass


@dataclass(frozen=True)
class CreateClientDTO:
    user_id: int
    name: str
    phone: str | None = None
