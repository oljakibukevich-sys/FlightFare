from database_manager import DatabaseManager


class FlightSearch:
    def __init__(self, database):
        self._database = database

    def search(self, origin, destination, date_from, date_to):
        if origin == destination:
            raise ValueError("Аеропорти повинні бути різними")

        if date_from > date_to:
            raise ValueError("Некоректний період пошуку")

        route = self._database.get_route(origin, destination)

        if route is None:
            return []

        return self._database.get_prices(
            route["_id"], date_from, date_to
        )

    def filter_prices(self, results, min_price, max_price):
        return [
            item for item in results
            if min_price <= item["price"] <= max_price
        ]

    def sort_results(self, results, field="price", reverse=False):
        return sorted(
            results,
            key=lambda item: item[field],
            reverse=reverse
        )
if __name__ == "__main__":
    from datetime import datetime

    database = DatabaseManager()
    search = FlightSearch(database)

    results = search.search(
        "DTW",
        "LAX",
        datetime(2022, 4, 1),
        datetime(2022, 10, 31)
    )

    print("Знайдено записів:", len(results))

    filtered = search.filter_prices(results, 100, 500)
    print("Після фільтрації:", len(filtered))

    sorted_results = search.sort_results(filtered)

    print("\nПерші 5 результатів:")

    for item in sorted_results[:5]:
        print(
            item["flight_date"].strftime("%d.%m.%Y"),
            item["price"],
            item["currency"]
        )