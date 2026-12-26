from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal

@dataclass(frozen=True)
class ParkingSession:
    arrival: datetime
    frequent_number: str | None = None

@dataclass(frozen=True)
class CompletedStay:
    arrival: datetime
    leave: datetime
    fee: Decimal

@dataclass
class CarAccount:
    car_identity: str
    active_session: ParkingSession | None = None
    history: list[CompletedStay] = field(default_factory=list)
    credit: Decimal = Decimal("0")

    @property
    def total_payment(self) -> Decimal:
        return sum((stay.fee for stay in self.history), Decimal("0"))