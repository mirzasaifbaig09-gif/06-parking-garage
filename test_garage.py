import unittest
from datetime import datetime, timedelta
from tempfile import TemporaryDirectory
from pathlib import Path
from models.vehicle import Vehicle, Motorcycle, Car, Truck
from models.garage import Garage, Level, Spot
from models.errors import GarageFullError, AlreadyParkedError, VehicleNotFoundError
from storage import empty_garage, save, load

class GarageTests(unittest.TestCase):
    def setUp(self):
        self.g = empty_garage()
        self.now = datetime(2026, 12, 14, 9)

    def test_fees(self):
        for vehicle, rate, cap in [(Motorcycle('M'), 1, 8), (Car('C'), 2, 15), (Truck('T'), 4.5, 30)]:
            self.assertEqual(vehicle.fee(15), 0)
            self.assertEqual(vehicle.fee(16), rate)
            self.assertEqual(vehicle.fee(1440), cap)
            self.assertEqual(vehicle.fee(1500), cap + rate)

    def test_best_fit(self):
        g = Garage([Level(1, [Spot('L', 3)]), Level(2, [Spot('S', 1)])])
        self.assertEqual(g.park(Motorcycle('M'), self.now).spot.id, 'S')
        self.assertEqual(g.park(Motorcycle('N'), self.now).spot.id, 'L')

    def test_level_priority(self):
        self.assertEqual(self.g.park(Car('C'), self.now).spot.id, '1-03')

    def test_truck_no_fit(self):
        g = Garage([Level(1, [Spot('M', 2)])])
        with self.assertRaises(GarageFullError):
            g.park(Truck('T'), self.now)

    def test_duplicate_and_missing(self):
        self.g.park(Car('abc'), self.now)
        with self.assertRaises(AlreadyParkedError):
            self.g.park(Car('ABC'), self.now)
        with self.assertRaises(VehicleNotFoundError):
            self.g.leave('unknown', self.now)

    def test_validation(self):
        self.assertEqual(Car('abc').plate, 'ABC')
        for bad in ('', 'A-B', 'A B'):
            with self.assertRaises(ValueError):
                Car(bad)
        with self.assertRaises(ValueError):
            Spot('S', 4)
        with self.assertRaises(TypeError):
            Vehicle('A')

    def test_reports(self):
        self.g.park(Car('C'), self.now)
        self.assertEqual(self.g.occupancy()[1][2], (1, 2))
        self.assertEqual(self.g.leave('c', self.now + timedelta(minutes=16)), 2)
        self.assertEqual(self.g.revenue_report()[0], 2)
        self.assertNotIn('C', self.g)

    def test_protocols(self):
        self.assertEqual(len(self.g), 12)
        self.assertEqual(len(list(self.g)), 2)
        self.assertIsInstance(next(iter(self.g)).spots, tuple)
        self.assertEqual(sorted([Car('B'), Car('A')])[0].plate, 'A')

    def test_mixed_estimates(self):
        for vehicle in (Motorcycle("M"), Car("C"), Truck("T")):
            self.g.park(vehicle, self.now)
        self.assertEqual(dict(self.g.active_fee_estimates(self.now + timedelta(minutes=16))), {"M": 1, "C": 2, "T": 4.5})

    def test_storage(self):
        self.g.park(Truck('T'), self.now)
        self.g.park(Car('C'), self.now)
        self.g.leave('C', self.now + timedelta(minutes=16))
        with TemporaryDirectory() as d:
            p = Path(d) / 'data.json'
            save(self.g, p)
            restored = load(p)
            self.assertEqual(restored.find('T').entry_time, self.now)
            self.assertEqual(restored.revenue_report()[0], 2)
            p.write_text('{broken')
            self.assertEqual(len(load(p)), 12)
            p.unlink()
            self.assertEqual(len(load(p)), 12)

if __name__ == '__main__':
    unittest.main()
