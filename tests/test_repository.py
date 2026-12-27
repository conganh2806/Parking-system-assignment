from datetime import datetime
from decimal import Decimal

import pytest

from parking_system.exceptions import StorageError
from parking_system.models import CarAccount, CompletedStay, ParkingSession
from parking_system.repository import JsonRepository


def test_given_saved_account_when_loaded_by_new_repository_then_return_same_data(tmp_path):
    path = tmp_path / "parking.json"
    account = CarAccount(
        "50A-12345",
        active_session=ParkingSession(datetime(2023, 11, 15, 8, 0), "12343"),
        history=[
            CompletedStay(
                arrival=datetime(2023, 11, 10, 8, 0),
                leave=datetime(2023, 11, 12, 19, 30),
                fee=Decimal("347.00"),
            )
        ],
        credit=Decimal("53.00"),
    )

    JsonRepository(path).save(account)

    assert JsonRepository(path).get("50A-12345") == account


def test_given_unknown_car_when_get_then_return_none(tmp_path):
    repository = JsonRepository(tmp_path / "parking.json")

    assert repository.get("59C-12345") is None


def test_given_two_cars_when_saved_then_keep_both(tmp_path):
    repository = JsonRepository(tmp_path / "parking.json")

    repository.save(CarAccount("50A-12345"))
    repository.save(CarAccount("59C-12345"))

    assert repository.get("50A-12345") == CarAccount("50A-12345")
    assert repository.get("59C-12345") == CarAccount("59C-12345")


def test_given_corrupted_file_when_get_then_raise_storage_error(tmp_path):
    path = tmp_path / "parking.json"
    path.write_text("{ not valid json", encoding="utf-8")

    with pytest.raises(StorageError):
        JsonRepository(path).get("50A-12345")


def test_given_corrupted_file_when_save_then_keep_file_unchanged(tmp_path):
    path = tmp_path / "parking.json"
    path.write_text("{ not valid json", encoding="utf-8")

    with pytest.raises(StorageError):
        JsonRepository(path).save(CarAccount("50A-12345"))

    assert path.read_text(encoding="utf-8") == "{ not valid json"