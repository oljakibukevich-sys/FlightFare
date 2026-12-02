from matplotlib.figure import Figure
import matplotlib.dates as mdates


class ChartBuilder:
    def __init__(self):
        self._figure = Figure(
            figsize=(8, 4),
            facecolor="white",
            layout="constrained"
        )

    def prepare_chart(self):
        self._figure.clear()
        ax = self._figure.add_subplot(111)

        ax.set_facecolor("white")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        ax.spines["left"].set_color("#303030")
        ax.spines["bottom"].set_color("#303030")

        ax.tick_params(colors="#303030", labelsize=9)
        ax.grid(axis="y", color="#303030", alpha=0.1)
        ax.set_axisbelow(True)

        return ax

    def plot_dynamics(self, dynamics):
        ax = self.prepare_chart()

        ax.plot(
            dynamics["snapshot_date"],
            dynamics["price"],
            color="#292929",
            linewidth=1.8
        )

        ax.fill_between(
            dynamics["snapshot_date"],
            dynamics["price"],
            color="#292929",
            alpha=0.06
        )

        ax.set_title(
            "Динаміка вартості авіаквитків",
            fontsize=12,
            loc="left",
            pad=12
        )

        ax.set_xlabel("Дата спостереження")
        ax.set_ylabel("Середня ціна, USD")

        ax.xaxis.set_major_locator(
            mdates.AutoDateLocator(minticks=3, maxticks=7)
        )

        ax.xaxis.set_major_formatter(
            mdates.DateFormatter("%d.%m.%Y")
        )

        return self._figure

    def plot_comparison(self, route_names, statistics):
        ax = self.prepare_chart()

        prices = [
            statistics["route1"]["mean"],
            statistics["route2"]["mean"]
        ]

        bars = ax.bar(
            route_names,
            prices,
            color=["#292929", "#777777"],
            width=0.45
        )

        ax.bar_label(
            bars,
            fmt="%.2f USD",
            padding=6,
            fontsize=10
        )

        ax.set_ylim(0, max(prices) * 1.2)

        ax.set_title(
            "Порівняння середньої вартості",
            fontsize=12,
            loc="left",
            pad=12
        )

        ax.set_ylabel("Ціна, USD")

        return self._figure

    def plot_distribution(self, results):
        ax = self.prepare_chart()

        prices = [item["price"] for item in results]

        ax.hist(
            prices,
            bins=20,
            color="#303030",
            edgecolor="white",
            linewidth=1
        )

        ax.set_title(
            "Розподіл вартості авіаквитків",
            fontsize=12,
            loc="left",
            pad=12
        )

        ax.set_xlabel("Ціна, USD")
        ax.set_ylabel("Кількість спостережень")

        return self._figure