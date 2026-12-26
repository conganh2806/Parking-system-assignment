from datetime import datetime

import pytest

from parking_system.exceptions import InvalidCarIdentityError, InvalidDateTimeFormatError, InvalidFrequentNumberError
from parking_system.validators import parse_datetime, validate_car_identity, validate_frequent_number


@pytest.mark.parametrize("car_identity", ["59C-12345", "01E-00001"])
def test_given_valid_car_identity_when_validated_then_return_it(car_identity):
    result = validate_car_identity(car_identity)

    assert result == car_identity


@pytest.mark.parametrize(
    "car_identity",
    [
        "5C-12345",      # only 1 digit at the start
        "59c-12345",     # lowercase letter
        "59C-123456",    # 6 digits at the end
        "",              # empty
    ],
)
def test_given_invalid_car_identity_when_validated_then_raise_error(car_identity):
    with pytest.raises(InvalidCarIdentityError):
        validate_car_identity(car_identity)

@pytest.mark.parametrize("number", ["12343", "11010"])
def test_given_valid_frequent_number_when_validated_then_return_it(number):
    assert validate_frequent_number(number) == number


@pytest.mark.parametrize(
    "number",
    [
        "12344",     # wrong check digit
        "11100",     # result is 10
        "1234",      # too short
        "123431",    # too long
        "abcde",     # not digits
    ],
)
def test_given_invalid_frequent_number_when_validated_then_raise_error(number):
    with pytest.raises(InvalidFrequentNumberError):
        validate_frequent_number(number)

def test_given_valid_text_when_parse_datetime_then_return_datetime():
    assert parse_datetime("2023-11-10 08:00") == datetime(2023, 11, 10, 8, 0)

@pytest.mark.parametrize(
    "text",
    [
        "2023/11/10 08:00",    # wrong separator
        "10-11-2023 08:00",    # wrong order
        "2023-02-30 08:00",    # this date doesn't exist
        "2023-11-10",          # no time
        "",                    # empty
    ],
)
def test_given_invalid_text_when_parse_datetime_then_raise_error(text):
    with pytest.raises(InvalidDateTimeFormatError):
        parse_datetime(text)