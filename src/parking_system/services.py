from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from parking_system.exceptions import CarAlreadyParkedError, CarNotFoundError, InsufficientPaymentError
from parking_system.models import CarAccount, CompletedStay, ParkingSession
from parking_system.pricing import calculate_price
from parking_system.repository import JsonRepository
from parking_system.validators import DATETIME_FORMAT, validate_car_identity, validate_frequent_number


@dataclass(frozen=True)
class Quote:
    fee: Decimal
    credit: Decimal

    @property
    def amount_due(self) -> Decimal:
        return max(self.fee - self.credit, Decimal("0"))
    
class ParkingService:
    def __init__(self, repository: JsonRepository) -> None:
        self._repository = repository

    def park(self, car_identity: str, arrival: datetime,
             frequent_number: str | None = None) -> None:
        validate_car_identity(car_identity)
        if frequent_number is not None:
            validate_frequent_number(frequent_number)

        account = self._repository.get(car_identity) or CarAccount(car_identity)
        if account.active_session is not None:
            raise CarAlreadyParkedError(f"Car {car_identity} is already parked.")

        account.active_session = ParkingSession(arrival, frequent_number)
        self._repository.save(account)

    def quote(self, car_identity: str, leave: datetime) -> Quote:
        account, session = self._get_parked_car(car_identity)
        return self._create_quote(account, session, leave)

    def pay(self, car_identity: str, leave: datetime, amount: Decimal) -> Decimal:
        """Close the parking session and return the customer's new credit."""
        account, session = self._get_parked_car(car_identity)
        quote = self._create_quote(account, session, leave)

        if amount < quote.amount_due:
            raise InsufficientPaymentError(
                f"Payment must be at least ${quote.amount_due:.2f}."
            )

        account.credit = account.credit + amount - quote.fee
        account.history.append(CompletedStay(session.arrival, leave, quote.fee))
        account.active_session = None
        self._repository.save(account)

        return account.credit

    def export_history(self, car_identity: str, folder: Path) -> Path:
        account = self._repository.get(car_identity)
        if account is None:
            raise CarNotFoundError(f"No records found for car {car_identity}.")

        lines = [
            f"Total payment: ${account.total_payment:.2f}",
            f"Available credits: ${account.credit:.2f}",
            "Parked Dates:",
        ]
        for stay in account.history:
            arrival = stay.arrival.strftime(DATETIME_FORMAT)
            leave = stay.leave.strftime(DATETIME_FORMAT)
            lines.append(f"{arrival} - {leave} ${stay.fee:.2f}")

        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{account.car_identity}.txt"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")

        return path

    def _get_parked_car(self, car_identity: str) -> tuple[CarAccount, ParkingSession]:
        account = self._repository.get(car_identity)
        if account is None or account.active_session is None:
            raise CarNotFoundError(f"Car {car_identity} is not parked here.")

        return account, account.active_session

    @staticmethod
    def _create_quote(account: CarAccount, session: ParkingSession,
                      leave: datetime) -> Quote:
        has_discount = session.frequent_number is not None
        fee = calculate_price(session.arrival, leave, has_discount)
        return Quote(fee=fee, credit=account.credit)
        
        