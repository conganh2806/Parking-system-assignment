import json
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from parking_system.models import CarAccount, CompletedStay, ParkingSession


def account_to_dict(account: CarAccount) -> dict:
    session = account.active_session
    return {
        "car_identity": account.car_identity,
        "active_session": None if session is None else {
            "arrival": session.arrival.isoformat(),
            "frequent_number": session.frequent_number,
        },
        "history": [
            {
                "arrival": stay.arrival.isoformat(),
                "leave": stay.leave.isoformat(),
                "fee": str(stay.fee),
            }
            for stay in account.history
        ],
        "credit": str(account.credit),
    }


def account_from_dict(data: dict) -> CarAccount:
    session = data["active_session"]
    return CarAccount(
        car_identity=data["car_identity"],
        active_session=None if session is None else ParkingSession(
            arrival = datetime.fromisoformat(session["arrival"]),
            frequent_number=session["frequent_number"],
        ),
        history=[
            CompletedStay(
                arrival=datetime.fromisoformat(stay["arrival"]),
                leave=datetime.fromisoformat(stay["leave"]),
                fee=Decimal(stay["fee"]),
            )
            for stay in data["history"]
        ],
        credit=Decimal(data["credit"]),
    )


class JsonRepository:
    def __init__(self, path: Path) -> None:
        self._path = path

    def get(self, car_identity: str) -> CarAccount | None:
        data = self._load_all().get(car_identity)
        return None if data is None else account_from_dict(data)

    def save(self, account: CarAccount) -> None:
        accounts = self._load_all()
        accounts[account.car_identity] = account_to_dict(account)
        self._path.write_text(json.dumps(accounts, indent=2), encoding="utf-8")

    def _load_all(self) -> dict:
        if not self._path.exists():
            return {}
        return json.loads(self._path.read_text(encoding="utf-8"))