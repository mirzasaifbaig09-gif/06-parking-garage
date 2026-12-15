# Defence practice (5–10 minutes)

## Demonstration
1. Run python3 main.py. Park a car with plate abc123 and show uppercase conversion.
2. Find ABC123, show occupancy, then try parking it again to demonstrate AlreadyParkedError.
3. Leave the car. A short stay is free. Show revenue report.
4. Park a truck, save and exit, run again and find the truck to demonstrate persistence.
5. Run python3 -m unittest -v to demonstrate edge cases without waiting 24 hours.

## Questions and answers
- Why ABC? Vehicle defines required_size() and fee(); an incomplete subclass cannot be instantiated.
- What is polymorphism? active_fee_estimates calls fee on mixed vehicles without checking their type. Each subclass implements its own rate and cap.
- Why property? A setter validates plate or size before storing in _plate or _size. A plain attribute would not enforce this rule.
- What is super()? Calls the parent constructor so each subclass reuses registration validation.
- What is composition? Garage holds Level objects, each Level holds Spot objects.
- Why tuple? It prevents callers from directly adding/removing elements of the internal spot list.
- What is a dataclass? It generates methods such as __init__, __repr__ and __eq__ for Ticket from its fields. frozen prevents direct field reassignment.
- What is a classmethod? Vehicle.from_dict receives cls and reconstructs the correct subclass from JSON type.
- What is a staticmethod? Garage.started_hours needs neither self nor cls; it rounds minutes into started hours.
- What is a class attribute? FREE_MINUTES belongs to Garage and is shared; _tickets belongs to each individual instance.
- What do magic methods do? len(garage) returns total spots; iteration returns levels; plate in garage checks active tickets; equality and ordering compare vehicle plates.
- How does best fit work? Build eligible free candidates, then select minimum (size, level number, spot ID).
- Why custom exceptions? Model raises specific errors; main catches GarageError and displays a message. The model never prints.
- What is JSON? Structured text; to_dict converts objects to dictionaries, from_dict reconstructs objects. ISO dates restore datetime.
- What is lambda? An anonymous function used as a sort key to order completed stays by minutes.

## Practise a live change
Change Car's rate in models/vehicle.py from 2.0 to 2.5. Predict the 16-minute fee and update the test expectation before rerunning. Then undo the practice change to restore teacher's specified rates.

## GitHub
Connect the project to the teacher-provided repository using its actual URL. Review and commit meaningful changes as you make them; do not fabricate prior activity. Push before the hand-in deadline. The supplied archive contains no remote connection or commits.
