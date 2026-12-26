from dataclasses import dataclass
from datetime import datetime, time, timedelta
import math
from decimal import ROUND_HALF_UP, Decimal

from parking_system.exceptions import InvalidParkingTimeError

@dataclass(frozen=True)
class DayRate:
    day_max_stay_hours: int
    day_price_per_hour: Decimal
    evening_price_per_hour: Decimal
    night_flat_price: Decimal


WEEKDAY_RATE = DayRate(
    day_max_stay_hours=2,
    day_price_per_hour=Decimal("10.00"),
    evening_price_per_hour=Decimal("5.00"),
    night_flat_price=Decimal("20.00"),
)

SATURDAY_RATE = DayRate(
    day_max_stay_hours=4,
    day_price_per_hour=Decimal("3.00"),
    evening_price_per_hour=Decimal("5.00"),
    night_flat_price=Decimal("20.00"),
)

SUNDAY_RATE = DayRate(
    day_max_stay_hours=8,
    day_price_per_hour=Decimal("2.00"),
    evening_price_per_hour=Decimal("5.00"),
    night_flat_price=Decimal("20.00"),
)

# Key = datetime.weekday(): Monday = 0 ... Sunday = 6
RATES: dict[int, DayRate] = {
    0: WEEKDAY_RATE,
    1: WEEKDAY_RATE,
    2: WEEKDAY_RATE,
    3: WEEKDAY_RATE,
    4: WEEKDAY_RATE,
    5: SATURDAY_RATE,
    6: SUNDAY_RATE,
}

DAY_DISCOUNT_MULTIPLIER = Decimal("0.9")         # customer pays 90%
OFF_PEAK_DISCOUNT_MULTIPLIER = Decimal("0.5")    # evening and night: pays 50%
EXCEEDED_HOUR_MULTIPLIER = 2

def overlap_hours(a_start: datetime, a_end: datetime,
                  b_start: datetime, b_end: datetime) -> int:
    start = max(a_start, b_start)
    end = min(a_end, b_end)

    if start >= end:
        return 0

    overlap_duration = end - start
    hours = overlap_duration.total_seconds() / 3600

    return math.ceil(hours)

def day_band_price(hours: int, rate: DayRate) -> Decimal:
    if hours <= 0:
        return Decimal("0")

    if hours <= rate.day_max_stay_hours:
        return Decimal(hours) * rate.day_price_per_hour

    exceeded_hours = hours - rate.day_max_stay_hours

    normal_price = Decimal(rate.day_max_stay_hours) * rate.day_price_per_hour
    exceeded_price = Decimal(exceeded_hours) * rate.day_price_per_hour * EXCEEDED_HOUR_MULTIPLIER

    return normal_price + exceeded_price

def calculate_price(arrival: datetime, leave: datetime, has_discount: bool) -> Decimal:
    if leave < arrival:
        raise InvalidParkingTimeError("Leave time cannot be before arrival time.")
    
    total = Decimal("0")
    midnight = datetime.combine(arrival.date(), time.min)


    while midnight < leave:
        rate = RATES[midnight.weekday()]

        day_start = datetime.combine(midnight.date(), time(8, 0))
        evening_start = datetime.combine(midnight.date(), time(17, 0))
        next_midnight = datetime.combine(midnight.date() + timedelta(days=1), time.min)

        night_hours = overlap_hours(arrival, leave, midnight, day_start)
        day_hours = overlap_hours(arrival, leave, day_start, evening_start)
        evening_hours = overlap_hours(arrival, leave, evening_start, next_midnight)

        night_price = rate.night_flat_price if night_hours > 0 else Decimal("0")
        day_price = day_band_price(day_hours, rate)
        evening_price = Decimal(evening_hours) * rate.evening_price_per_hour

        if has_discount:
            night_price *= OFF_PEAK_DISCOUNT_MULTIPLIER
            day_price *= DAY_DISCOUNT_MULTIPLIER
            evening_price *= OFF_PEAK_DISCOUNT_MULTIPLIER

        total += night_price + day_price + evening_price
        midnight = next_midnight

    return total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)



