## UML class diagram

```mermaid
classDiagram
    class User {
        +id: Integer
        +username: String
        +email: String
        /is_driver: Boolean
    }

    class Driver {
        +id: Integer
        +user: User
    }

    class Bus {
        +id: Integer
        +licence_plate: String
    }

    class BusShift {
        +id: Integer
        +driver: Driver
        +bus: Bus
        /departure_at: DateTime
        /arrival_at: DateTime
        /duration: Duration
    }

    class BusStop {
        +id: Integer
        +bus_shift: BusShift
        +place: Place
        +scheduled_at: DateTime
        +order: Integer
    }

    class Place {
        +id: Integer
        +name: String
        +longitude: Decimal
        +latitude: Decimal
    }

    Driver "0..1" --> "1" User : user
    BusShift "0..*" --> "1" Driver : driver
    BusShift "0..*" --> "1" Bus : bus
    BusShift "1" *-- "2..*" BusStop : stops
    BusStop "0..*" --> "1" Place : place
```

### Derived properties

These properties are calculated and are not stored in the database:

- `User.is_driver` indicates whether a `Driver` profile exists for the user.
- `BusShift.departure_at` is calculated from the first scheduled stop.
- `BusShift.arrival_at` is calculated from the last scheduled stop.
- `BusShift.duration` is calculated from the departure and arrival datetimes.

### Business rules

- A bus shift must have exactly one driver and one bus.
- A bus shift must have at least two stops.
- Each stop must belong to exactly one bus shift.
- Stop order must be unique within a bus shift.
- Stop times must follow the stop order.
- The last stop time must be later than the first stop time.
