from datetime import datetime
from decimal import Decimal
import re

from parking_system.exceptions import (
    InvalidAmountError,
    InvalidCarIdentityError,
    InvalidDateTimeFormatError,
    InvalidFrequentNumberError,
)
CAR_IDENTITY_PATTERN = r"[0-9]{2}[A-Z]-[0-9]{5}"
FREQUENT_NUMBER_PATTERN = r"[0-9]{5}"
CHECK_DIGIT_WEIGHTS = (5, 4, 3, 2)
AMOUNT_PATTERN = r"[0-9]+(\.[0-9]{1,2})?"
DATETIME_FORMAT = "%Y-%m-%d %H:%M"

def validate_car_identity(text: str) -> str:
    if not re.fullmatch(CAR_IDENTITY_PATTERN, text):
        raise InvalidCarIdentityError("Car identity is not in a valid format.")

    return text

def validate_frequent_number(text: str) -> str:
    if not re.fullmatch(FREQUENT_NUMBER_PATTERN, text):
        raise InvalidFrequentNumberError("Car identity must look like 59C-12345.")

    weighted_sum = 0
    for digit, weight in zip(text[:4], CHECK_DIGIT_WEIGHTS):
        weighted_sum += int(digit) * weight

    check_digit = 11 - weighted_sum % 11
    if check_digit == 11:
        check_digit = 0

    if check_digit == 10 or check_digit != int(text[4]):
        raise InvalidFrequentNumberError("Car identity must look like 59C-12345.")

    return text

def parse_datetime(text: str) -> datetime:
    try:
        return datetime.strptime(text, DATETIME_FORMAT)
    except ValueError as error:
        raise InvalidDateTimeFormatError(
            "Date and time must look like 2023-11-10 08:00."
        ) from error


def parse_amount(text: str) -> Decimal:
    if not re.fullmatch(AMOUNT_PATTERN, text):
        raise InvalidAmountError("Payment must be a number like 50 or 50.46.")

    return Decimal(text)
