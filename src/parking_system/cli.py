from datetime import datetime
from decimal import Decimal
from pathlib import Path

from parking_system.exceptions import (
    InsufficientPaymentError,
    InvalidAmountError,
    ParkingError,
)
from parking_system.repository import JsonRepository
from parking_system.services import ParkingService
from parking_system.validators import parse_amount, parse_datetime

DATA_FILE = Path("data") / "parking.json"
HISTORY_FOLDER = Path("history")


def read_text(prompt: str) -> str:
    return input(prompt).strip()


def read_leave_time() -> datetime:
    text = read_text("Leave time (press Enter for now): ")
    if text:
        return parse_datetime(text)

    return datetime.now().replace(second=0, microsecond=0)


def park(service: ParkingService) -> None:
    arrival = parse_datetime(read_text("Arrival time (YYYY-MM-DD HH:MM): "))
    car_identity = read_text("Car identity: ")
    frequent_number = read_text("Frequent parking number (press Enter to skip): ") or None

    service.park(car_identity, arrival, frequent_number)
    print(f"Car {car_identity} is parked.")


def pickup(service: ParkingService) -> None:
    car_identity = read_text("Car identity: ")
    leave = read_leave_time()
    quote = service.quote(car_identity, leave)

    print(f"Parking price: ${quote.fee:.2f}")
    print(f"Available credits: ${quote.credit:.2f}")
    print(f"Amount due: ${quote.amount_due:.2f}")

    if quote.amount_due == 0:
        new_credit = service.pay(car_identity, leave, Decimal("0"))
    else:
        new_credit = ask_for_payment(service, car_identity, leave)

    print(f"Thank you! Remaining credits: ${new_credit:.2f}")


def ask_for_payment(service: ParkingService, car_identity: str, leave: datetime) -> Decimal:
    while True:
        try:
            amount = parse_amount(read_text("Payment amount: "))
            return service.pay(car_identity, leave, amount)
        except (InvalidAmountError, InsufficientPaymentError) as error:
            print(f"Error: {error}")


def history(service: ParkingService) -> None:
    path = service.export_history(read_text("Car identity: "), HISTORY_FOLDER)
    print(f"History exported to {path}")


ACTIONS = {
    "park": park,
    "pickup": pickup,
    "history": history,
}


def run_menu(service: ParkingService) -> None:
    while True:
        choice = read_text("\nChoose an option (park / pickup / history / exit): ").lower()

        if choice == "exit":
            return

        action = ACTIONS.get(choice)
        if action is None:
            print("Error: Please choose park, pickup, history or exit.")
            continue

        try:
            action(service)
        except ParkingError as error:
            print(f"Error: {error}")


def main() -> None:
    service = ParkingService(JsonRepository(DATA_FILE))
    try:
        run_menu(service)
    except (KeyboardInterrupt, EOFError):
        print()
    print("Goodbye!")


if __name__ == "__main__":
    main()
