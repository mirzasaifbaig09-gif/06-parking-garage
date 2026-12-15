from abc import ABC, abstractmethod
import re

class Vehicle(ABC):
    def __init__(self, plate):
        self.plate = plate

    @property
    def plate(self):
        return self._plate

    @plate.setter
    def plate(self, value):
        if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9]+', value.strip()):
            raise ValueError('Plate must contain only letters and digits.')
        self._plate = value.strip().upper()

    @abstractmethod
    def required_size(self):
        pass

    @abstractmethod
    def fee(self, minutes):
        pass

    def _charge(self, minutes, rate, cap):
        from .garage import Garage
        if minutes < 0:
            raise ValueError('Negative duration.')
        if minutes <= Garage.FREE_MINUTES:
            return 0.0
        days, remainder = divmod(minutes, 1440)
        # Free allowance applies once, at the beginning of the stay.
        if days == 0:
            return min(cap, Garage.started_hours(remainder - Garage.FREE_MINUTES) * rate)
        return days * cap + min(cap, Garage.started_hours(remainder) * rate)

    def __eq__(self, other):
        if not isinstance(other, Vehicle):
            return NotImplemented
        return self.plate == other.plate

    def __lt__(self, other):
        if not isinstance(other, Vehicle):
            return NotImplemented
        return self.plate < other.plate

    def __str__(self):
        return f'{type(self).__name__} {self.plate}'

    def __repr__(self):
        return f'{type(self).__name__}({self.plate!r})'

    def to_dict(self):
        return {'type': type(self).__name__.lower(), 'plate': self.plate}

    @classmethod
    def from_dict(cls, data):
        types = {'motorcycle': Motorcycle, 'car': Car, 'truck': Truck}
        return types[data['type']](data['plate'])

class Motorcycle(Vehicle):
    def __init__(self, plate):
        super().__init__(plate)

    def required_size(self):
        return 1

    def fee(self, minutes):
        return self._charge(minutes, 1.0, 8.0)

class Car(Vehicle):
    def __init__(self, plate):
        super().__init__(plate)

    def required_size(self):
        return 2

    def fee(self, minutes):
        return self._charge(minutes, 2.0, 15.0)

class Truck(Vehicle):
    def __init__(self, plate):
        super().__init__(plate)

    def required_size(self):
        return 3

    def fee(self, minutes):
        return self._charge(minutes, 4.5, 30.0)
