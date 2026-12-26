from datetime import datetime
from decimal import Decimal

from parking_system.models import CarAccount, CompletedStay


def test_given_a_new_car_acount_when_total_payment_then_return_zero():
    account = CarAccount(car_identity="50A-12345")

    assert account.total_payment == Decimal("0")

def test_given_two_completed_stays_when_total_payment_then_return_sum_of_fees():
    account = CarAccount(
        "50A-12345",
        history=[
            CompletedStay(
                arrival=datetime(2023, 11, 10, 8, 0),
                leave=datetime(2023, 11, 12, 19, 30),
                fee=Decimal("347.00"),
            ),
            CompletedStay(
                arrival=datetime(2023, 11, 15, 8, 0),
                leave=datetime(2023, 11, 15, 9, 30),
                fee=Decimal("20.00"),
            ),
        ],
    )

    assert account.total_payment == Decimal("367.00")