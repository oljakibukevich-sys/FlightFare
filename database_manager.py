from database import db, client


class DatabaseManager:
    def __init__(self):
        self._db = db

    def connect(self):
        client.admin.command("ping")
        return True

    def get_airports(self):
        return list(
            self._db.airports.find().sort("iata_code", 1)
        )

    def get_route(self, origin, destination):
        return self._db.routes.find_one({
            "route_code": f"{origin}-{destination}"
        })

    def get_prices(self, route_id, date_from, date_to):
        return list(self._db.daily_price_snapshots.find({
            "route_id": route_id,
            "flight_date": {
                "$gte": date_from,
                "$lte": date_to
            }
        }))
if __name__ == "__main__":
    manager = DatabaseManager()

    if manager.connect():
        print("Підключення успішне!")

    airports = manager.get_airports()

    print("Кількість аеропортів:", len(airports))

    for airport in airports:
        print(airport["iata_code"], airport["city"])
