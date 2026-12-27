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
    
class StorageError(ParkingError):
    """Raised when the data file cannot be read."""
    
class CarAlreadyParkedError(ParkingError):
    """Raised when parking a car that has not been picked up yet."""
    
class CarNotFoundError(ParkingError):
    """Raised when there is no matching record for the car."""
    
class InsufficientPaymentError(ParkingError):
    """Raised when the payment is less than the amount due."""

class InvalidAmountError(ParkingError):
    """Raised when a payment amount is not a valid money value."""

