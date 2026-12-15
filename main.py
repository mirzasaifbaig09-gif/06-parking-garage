from datetime import datetime
from models.vehicle import Motorcycle, Car, Truck
from models.errors import GarageError
from storage import load, save

MENU = '''\n1. Park a vehicle
2. Vehicle leaves (prints the fee)
3. Find a vehicle
4. Show occupancy
5. Revenue report
6. Save and exit'''

def main():
    garage = load()
    types = {'1': Motorcycle, '2': Car, '3': Truck}
    while True:
        print(MENU)
        try:
            choice = input('Choice: ').strip()
            if choice == '1':
                kind = input('1 Motorcycle / 2 Car / 3 Truck: ').strip()
                if kind not in types:
                    raise ValueError('Unknown vehicle type.')
                vehicle = types[kind](input('Plate: '))
                print(garage.park(vehicle, datetime.now()))
            elif choice == '2':
                print(f'Fee: EUR {garage.leave(input("Plate: "), datetime.now()):.2f}')
            elif choice == '3':
                print(garage.find(input('Plate: ')))
            elif choice == '4':
                for level, sizes in garage.occupancy().items():
                    print(f'Level {level}:')
                    for size, (free, total) in sizes.items():
                        print(f'  Size {size}: {free}/{total} free')
            elif choice == '5':
                total, history = garage.revenue_report()
                print(f'Revenue: EUR {total:.2f}')
                for row in history:
                    print(f"{row['plate']}: {row['minutes']} minutes, EUR {row['fee']:.2f}")
                for plate, estimate in garage.active_fee_estimates(datetime.now()):
                    print(f'{plate}: current unpaid estimate EUR {estimate:.2f}')
            elif choice == '6':
                save(garage)
                print('Saved. Goodbye!')
                break
            else:
                print('Choose a number from 1 to 6.')
        except (GarageError, ValueError, OSError) as error:
            print(f'Error: {error}')
        except (EOFError, KeyboardInterrupt):
            print('\nInput ended. Attempting to save.')
            try:
                save(garage)
            except OSError as error:
                print(f'Could not save: {error}')
            break

if __name__ == '__main__':
    main()
