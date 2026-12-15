class GarageError(Exception):
    pass

class GarageFullError(GarageError):
    pass

class VehicleNotFoundError(GarageError):
    pass

class AlreadyParkedError(GarageError):
    pass
