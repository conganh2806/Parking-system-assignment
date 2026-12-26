from datetime import datetime, timedelta
from decimal import Decimal

import pytest
from parking_system.exceptions import InvalidParkingTimeError
from parking_system.pricing import RATES, calculate_price, day_band_price, overlap_hours


def test_given_stay_fully_inside_window_when_overlap_then_return_full_hours():
    stay_start = datetime(2023, 11, 10, 8, 0)
    stay_end = datetime(2023, 11, 10, 17, 0)
    window_start = datetime(2023, 11, 10, 8, 0)
    window_end = datetime(2023, 11, 10, 17, 0)

    result = overlap_hours(stay_start, stay_end, window_start, window_end)

    assert result == 9


def test_given_no_overlap_when_stay_is_before_window_then_return_zero():
    stay_start = datetime(2023, 11, 10, 18, 0)
    stay_end = datetime(2023, 11, 10, 20, 0)
    window_start = datetime(2023, 11, 11, 8, 0)
    window_end = datetime(2023, 11, 11, 17, 0)

    result = overlap_hours(stay_start, stay_end, window_start, window_end)

    assert result == 0


def test_given_partial_hour_when_overlap_then_round_up():
    stay_start = datetime(2023, 11, 12, 17, 0)
    stay_end = datetime(2023, 11, 12, 19, 30)
    window_start = datetime(2023, 11, 12, 17, 0)
    window_end = datetime(2023, 11, 12, 0, 0) + timedelta(days=1)

    result = overlap_hours(stay_start, stay_end, window_start, window_end)

    assert result == 3


def test_given_stay_starts_mid_window_when_overlap_then_count_only_inside_part():
    stay_start = datetime(2023, 11, 10, 16, 30)
    stay_end = datetime(2023, 11, 10, 18, 0)
    window_start = datetime(2023, 11, 10, 8, 0)
    window_end = datetime(2023, 11, 10, 17, 0)

    result = overlap_hours(stay_start, stay_end, window_start, window_end)

    assert result == 1


def test_given_stay_starts_at_window_end_when_overlap_then_return_zero():
    stay_start = datetime(2023, 11, 10, 17, 0)
    stay_end = datetime(2023, 11, 10, 18, 0)
    window_start = datetime(2023, 11, 10, 8, 0)
    window_end = datetime(2023, 11, 10, 17, 0)

    result = overlap_hours(stay_start, stay_end, window_start, window_end)

    assert result == 0

def test_given_sunday_when_get_rate_then_max_stay_is_8():
    assert RATES[6].day_max_stay_hours == 8


def test_given_friday_when_get_rate_then_day_price_is_10():
    assert RATES[4].day_price_per_hour == Decimal("10.00")


def test_given_rates_table_when_checked_then_all_7_days_exist():    
    assert len(RATES) == 7

def test_given_friday_hours_over_max_stay_when_day_band_price_then_charge_double_for_exceeded_hours():
    result = day_band_price(9, RATES[4])
    
    assert result == Decimal("160.00")


def test_given_saturday_hours_over_max_stay_when_day_band_price_then_charge_double_for_exceeded_hours():
    result = day_band_price(9, RATES[5])

    assert result == Decimal("42.00")


def test_given_hours_equal_max_stay_when_day_band_price_then_charge_normal_price():
    result = day_band_price(2, RATES[4])

    assert result == Decimal("20.00")


def test_given_zero_hours_when_day_band_price_then_return_zero():
    result = day_band_price(0, RATES[4])

    assert result == Decimal("0")

def test_given_case_1_stay_without_discount_when_calculate_price_then_return_347():
    arrival = datetime(2023, 11, 10, 8, 0)
    leave = datetime(2023, 11, 12, 19, 30)

    result = calculate_price(arrival, leave, has_discount=False)

    assert str(result) == "347.00"
    assert result == Decimal("347.00")


def test_given_case_2_stay_with_discount_when_calculate_price_then_return_262_30():
    arrival = datetime(2023, 11, 10, 8, 0)
    leave = datetime(2023, 11, 12, 19, 30)

    result = calculate_price(arrival, leave, has_discount=True)

    assert result == Decimal("262.30")


def test_given_short_wednesday_stay_when_calculate_price_then_return_20():
    arrival = datetime(2023, 11, 15, 8, 0)
    leave = datetime(2023, 11, 15, 9, 30)

    result = calculate_price(arrival, leave, has_discount=False)

    assert result == Decimal("20.00")

def test_given_stay_crosses_midnight_when_calculate_price_then_charge_evening_and_night():
    arrival = datetime(2023, 11, 15, 23, 30)
    leave = datetime(2023, 11, 16, 0, 30)

    result = calculate_price(arrival, leave, has_discount=False)

    assert result == Decimal("25.00")

def test_given_leave_before_arrival_when_calculate_price_then_raise_error():
    arrival = datetime(2023, 11, 10, 8, 0)
    leave = datetime(2023, 11, 9, 8, 0)

    with pytest.raises(InvalidParkingTimeError):
        calculate_price(arrival, leave, has_discount=False)

def test_given_stay_crosses_8am_when_calculate_price_then_charge_night_and_day():
    arrival = datetime(2023, 11, 15, 7, 30)
    leave = datetime(2023, 11, 15, 8, 30)

    result = calculate_price(arrival, leave, has_discount=False)

    assert result == Decimal("30.00")


def test_given_leave_at_midnight_when_calculate_price_then_no_next_night_fee():
    arrival = datetime(2023, 11, 10, 17, 0)
    leave = datetime(2023, 11, 11, 0, 0)

    result = calculate_price(arrival, leave, has_discount=False)

    assert result == Decimal("35.00")
