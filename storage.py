import json
from pathlib import Path
from models.garage import Garage, Level, Spot
from models.errors import GarageError

DATA = Path(__file__).parent / 'data' / 'garage.json'

def empty_garage():
    return Garage([Level(n, [Spot(f'{n}-{i:02}', size) for i, size in
                             enumerate((1, 1, 2, 2, 3, 3), 1)]) for n in (1, 2)])

def load(path=DATA):
    try:
        with open(path, encoding='utf-8') as file:
            garage = Garage.from_dict(json.load(file))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, GarageError) as error:
        print(f'No usable saved data ({error}). Starting with empty garage.')
        return empty_garage()
    else:
        return garage
    finally:
        print('Loading finished.')

def save(garage, path=DATA):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix('.tmp')
    with temp.open('w', encoding='utf-8') as file:
        json.dump(garage.to_dict(), file, indent=2)
    temp.replace(path)
