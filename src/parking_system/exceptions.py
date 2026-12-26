from datetime import datetime


class ParkingError(Exception):
    """Base class for all errors in the parking system."""

class InvalidParkingTimeError(ParkingError):
    """Raised when the leave time is before the arrival time."""

class InvalidCarIdentityError(ParkingError):
    """Raised when the car identity is not in a valid format."""

class InvalidFrequentNumberError(ParkingError):
    """Raised when the frequent parking number is not valid."""

class InvalidDateTimeFormatError(ParkingError):
    """Raised when the date time format is not valid."""