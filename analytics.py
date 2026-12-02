import pandas as pd


class PriceAnalytics:
    def __init__(self):
        self._data = pd.DataFrame()

    def calculate_statistics(self, results):
        if not results:
            return {}

        self._data = pd.DataFrame(results)
        prices = self._data["price"]

        return {
            "count": len(prices),
            "min": round(prices.min(), 2),
            "max": round(prices.max(), 2),
            "mean": round(prices.mean(), 2),
            "median": round(prices.median(), 2),
            "p10": round(prices.quantile(0.1), 2)
        }

    def analyze_dynamics(self, results):
        if not results:
            return pd.DataFrame()

        data = pd.DataFrame(results)

        dynamics = data.groupby("snapshot_date")["price"].mean()
        dynamics = dynamics.round(2).reset_index()

        return dynamics

    def compare_routes(self, results1, results2):
        return {
            "route1": self.calculate_statistics(results1),
            "route2": self.calculate_statistics(results2)
        }
if __name__ == "__main__":
    from datetime import datetime
    from database_manager import DatabaseManager
    from search import FlightSearch

    database = DatabaseManager()
    search = FlightSearch(database)
    analytics = PriceAnalytics()

    results = search.search(
        "DTW",
        "LAX",
        datetime(2022, 4, 1),
        datetime(2022, 10, 31)
    )

    statistics = analytics.calculate_statistics(results)

    print("Статистичні показники:")
    print("Кількість:", statistics["count"])
    print("Мінімальна ціна:", statistics["min"])
    print("Максимальна ціна:", statistics["max"])
    print("Середня ціна:", statistics["mean"])
    print("Медіана:", statistics["median"])
    print("10-й процентиль:", statistics["p10"])

    print("\nДинаміка цін:")
    print(analytics.analyze_dynamics(results).head())