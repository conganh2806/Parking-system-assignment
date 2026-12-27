from datetime import datetime
from decimal import Decimal

import pytest

from parking_system.exceptions import (
    CarAlreadyParkedError,
    CarNotFoundError,
    InsufficientPaymentError,
    InvalidCarIdentityError,
    InvalidFrequentNumberError,
)
from parking_system.repository import JsonRepository
from parking_system.services import ParkingService

CAR = "50A-12345"
FRIDAY_ARRIVAL = datetime(2023, 11, 10, 8, 0)
SUNDAY_LEAVE = datetime(2023, 11, 12, 19, 30)
WEDNESDAY_ARRIVAL = datetime(2023, 11, 15, 8, 0)
WEDNESDAY_LEAVE = datetime(2023, 11, 15, 9, 30)


@pytest.fixture
def service(tmp_path):
    return ParkingService(JsonRepository(tmp_path / "parking.json"))


def test_given_parked_car_when_park_again_then_raise_error(service):
    service.park(CAR, FRIDAY_ARRIVAL)

    with pytest.raises(CarAlreadyParkedError):
        service.park(CAR, WEDNESDAY_ARRIVAL)


def test_given_invalid_car_identity_when_park_then_raise_error(service):
    with pytest.raises(InvalidCarIdentityError):
        service.park("invalid", FRIDAY_ARRIVAL)


def test_given_invalid_frequent_number_when_park_then_raise_error(service):
    with pytest.raises(InvalidFrequentNumberError):
        service.park(CAR, FRIDAY_ARRIVAL, "12344")


def test_given_unknown_car_when_quote_then_raise_error(service):
    with pytest.raises(CarNotFoundError):
        service.quote(CAR, SUNDAY_LEAVE)


def test_given_frequent_number_when_quote_then_apply_discount(service):
    service.park(CAR, FRIDAY_ARRIVAL, "12343")

    assert service.quote(CAR, SUNDAY_LEAVE).fee == Decimal("262.30")


def test_given_payment_less_than_amount_due_when_pay_then_raise_error_and_keep_car_parked(service):
    service.park(CAR, FRIDAY_ARRIVAL)

    with pytest.raises(InsufficientPaymentError):
        service.pay(CAR, SUNDAY_LEAVE, Decimal("346.99"))

    assert service.quote(CAR, SUNDAY_LEAVE).amount_due == Decimal("347.00")


def test_given_overpayment_when_pay_then_keep_exceeded_amount_as_credit(service):
    service.park(CAR, FRIDAY_ARRIVAL)

    assert service.pay(CAR, SUNDAY_LEAVE, Decimal("400")) == Decimal("53.00")


def test_given_credit_less_than_fee_when_quote_then_amount_due_is_the_difference(service):
    service.park(CAR, FRIDAY_ARRIVAL)
    service.pay(CAR, SUNDAY_LEAVE, Decimal("352"))
    service.park(CAR, WEDNESDAY_ARRIVAL)

    assert service.quote(CAR, WEDNESDAY_LEAVE).amount_due == Decimal("15.00")


def test_given_picked_up_car_when_pay_again_then_raise_error(service):
    service.park(CAR, FRIDAY_ARRIVAL)
    service.pay(CAR, SUNDAY_LEAVE, Decimal("347"))

    with pytest.raises(CarNotFoundError):
        service.pay(CAR, SUNDAY_LEAVE, Decimal("347"))


def test_given_unknown_car_when_export_history_then_raise_error(service, tmp_path):
    with pytest.raises(CarNotFoundError):
        service.export_history(CAR, tmp_path)


def test_given_two_stays_when_export_history_then_match_sample_file(service, tmp_path):
    service.park(CAR, FRIDAY_ARRIVAL)
    service.pay(CAR, SUNDAY_LEAVE, Decimal("400"))
    service.park(CAR, WEDNESDAY_ARRIVAL)
    service.pay(CAR, WEDNESDAY_LEAVE, Decimal("0"))

    path = service.export_history(CAR, tmp_path)

    assert path.name == "50A-12345.txt"
    assert path.read_text(encoding="utf-8") == (
        "Total payment: $367.00\n"
        "Available credits: $33.00\n"
        "Parked Dates:\n"
        "2023-11-10 08:00 - 2023-11-12 19:30 $347.00\n"
        "2023-11-15 08:00 - 2023-11-15 09:30 $20.00\n"
    )
