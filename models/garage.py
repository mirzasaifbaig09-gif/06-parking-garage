from dataclasses import dataclass
from datetime import datetime
from math import ceil
from .vehicle import Vehicle
from .errors import AlreadyParkedError, GarageFullError, VehicleNotFoundError

class Spot:
    def __init__(self, id, size):
        self._id = id
        self._vehicle = None
        self.size = size

    @property
    def id(self):
        return self._id

    @property
    def vehicle(self):
        return self._vehicle

    @property
    def size(self):
        return self._size

    @size.setter
    def size(self, value):
        if type(value) is not int or value not in (1, 2, 3):
            raise ValueError('Size must be 1, 2 or 3.')
        if self.vehicle is not None and value < self.vehicle.required_size():
            raise ValueError('Spot too small for current vehicle.')
        self._size = value

    def occupy(self, vehicle):
        if self.vehicle is not None or self.size < vehicle.required_size():
            raise GarageFullError('Spot unavailable.')
        self._vehicle = vehicle

    def release(self):
        self._vehicle = None

    def __str__(self):
        return f'{self.id}: size {self.size}, {self.vehicle or "free"}'

    def __repr__(self):
        return f'Spot({self.id!r}, {self.size})'

    def to_dict(self):
        return {'id': self.id, 'size': self.size}

    @classmethod
    def from_dict(cls, data):
        return cls(data['id'], data['size'])

class Level:
    def __init__(self, number, spots):
        self._number = number
        self._spots = list(spots)

    @property
    def number(self):
        return self._number

    @property
    def spots(self):
        return tuple(self._spots)

    def __str__(self):
        return f'Level {self.number}: {len(self.spots)} spots'

    def __repr__(self):
        return f'Level({self.number!r}, {self.spots!r})'

    def to_dict(self):
        return {'number': self.number, 'spots': [s.to_dict() for s in self.spots]}

    @classmethod
    def from_dict(cls, data):
        return cls(data['number'], [Spot.from_dict(s) for s in data['spots']])

@dataclass(frozen=True)
class Ticket:
    vehicle: Vehicle
    spot: Spot
    entry_time: datetime

    def __str__(self):
        return f'{self.vehicle} at {self.spot.id} since {self.entry_time}'

    def __lt__(self, other):
        if not isinstance(other, Ticket):
            return NotImplemented
        return self.entry_time < other.entry_time

    def to_dict(self):
        return {'vehicle': self.vehicle.to_dict(), 'spot': self.spot.id,
                'entry_time': self.entry_time.isoformat()}

    @classmethod
    def from_dict(cls, data, spots):
        return cls(Vehicle.from_dict(data['vehicle']), spots[data['spot']],
                   datetime.fromisoformat(data['entry_time']))

class Garage:
    FREE_MINUTES = 15

    def __init__(self, levels):
        self._levels = list(levels)
        self._tickets = {}
        self._history = []

    @staticmethod
    def started_hours(minutes):
        if minutes < 0:
            raise ValueError('Negative duration.')
        return ceil(minutes / 60)

    def __len__(self):
        return sum(len(level.spots) for level in self._levels)

    def __iter__(self):
        return iter(tuple(self._levels))

    def __contains__(self, plate):
        return plate.strip().upper() in self._tickets

    def __str__(self):
        return f'Garage: {len(self._tickets)}/{len(self)} occupied'

    def __repr__(self):
        return f'Garage({self._levels!r})'

    def park(self, vehicle, entry_time):
        if vehicle.plate in self:
            raise AlreadyParkedError('Vehicle already parked.')
        candidates = [(s.size, level.number, s.id, s) for level in self
                      for s in level.spots if s.vehicle is None and s.size >= vehicle.required_size()]
        if not candidates:
            raise GarageFullError('No suitable free spot.')
        spot = min(candidates, key=lambda item: item[:3])[3]
        spot.occupy(vehicle)
        ticket = Ticket(vehicle, spot, entry_time)
        self._tickets[vehicle.plate] = ticket
        return ticket

    def find(self, plate):
        key = plate.strip().upper()
        if key not in self._tickets:
            raise VehicleNotFoundError('Vehicle not parked.')
        return self._tickets[key]

    def leave(self, plate, exit_time):
        ticket = self.find(plate)
        seconds = (exit_time - ticket.entry_time).total_seconds()
        if seconds < 0:
            raise ValueError('Exit cannot precede entry.')
        minutes = ceil(seconds / 60)
        fee = ticket.vehicle.fee(minutes)
        self._history.append({'plate': ticket.vehicle.plate, 'minutes': minutes, 'fee': fee})
        ticket.spot.release()
        del self._tickets[ticket.vehicle.plate]
        return fee

    def occupancy(self):
        return {level.number: {size: (sum(s.vehicle is None for s in level.spots if s.size == size),
                                      sum(s.size == size for s in level.spots))
                               for size in (1, 2, 3)} for level in self}

    def revenue_report(self):
        return sum(r['fee'] for r in self._history), sorted(
            [dict(r) for r in self._history], key=lambda r: r['minutes'], reverse=True)

    def active_fee_estimates(self, now):
        # Polymorphism: the same fee method works for all vehicle subclasses.
        return [(ticket.vehicle.plate, ticket.vehicle.fee(max(0, ceil(
            (now - ticket.entry_time).total_seconds() / 60))))
                for ticket in self._tickets.values()]

    def to_dict(self):
        return {'levels': [level.to_dict() for level in self],
                'tickets': [ticket.to_dict() for ticket in self._tickets.values()],
                'history': [dict(r) for r in self._history]}

    @classmethod
    def from_dict(cls, data):
        garage = cls([Level.from_dict(d) for d in data['levels']])
        spots = {s.id: s for level in garage for s in level.spots}
        if len(spots) != len(garage):
            raise ValueError('Duplicate spot IDs.')
        for d in data['tickets']:
            ticket = Ticket.from_dict(d, spots)
            if ticket.vehicle.plate in garage:
                raise AlreadyParkedError('Duplicate ticket.')
            ticket.spot.occupy(ticket.vehicle)
            garage._tickets[ticket.vehicle.plate] = ticket
        for r in data['history']:
            if not isinstance(r['plate'], str) or type(r['minutes']) is not int or r['minutes'] < 0 or not isinstance(r['fee'], (int, float)) or r['fee'] < 0:
                raise ValueError('Invalid history.')
            garage._history.append(dict(r))
        return garage
