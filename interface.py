from datetime import datetime

from PySide6.QtCore import Qt, QDate
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QLabel, QPushButton, QComboBox,
    QDateEdit, QDoubleSpinBox, QTableWidget,
    QTableWidgetItem, QMessageBox, QFileDialog,
    QHeaderView, QStackedWidget, QFrame,
    QButtonGroup, QSplitter, QScrollArea
)

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg

from database_manager import DatabaseManager
from search import FlightSearch
from analytics import PriceAnalytics
from charts import ChartBuilder
from reports import ReportManager


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self._database = DatabaseManager()
        self._database.connect()

        self._search = FlightSearch(self._database)
        self._analytics = PriceAnalytics()
        self._charts = ChartBuilder()
        self._comparison_charts = ChartBuilder()
        self._reports = ReportManager(self._database)

        self.results = []
        self.statistics = {}
        self.saved_searches = []
        self.saved_reports = []
        self.current_search = None
        self.current_filters = {}

        self.airports = self._database.get_airports()

        self.stat_names = {
            "count": "Спостереження",
            "min": "Мінімальна ціна",
            "max": "Максимальна ціна",
            "mean": "Середня ціна",
            "median": "Медіанна ціна",
            "p10": "10-й процентиль"
        }

        self.setWindowTitle("FlightFare")
        self.resize(1200, 750)
        self.setMinimumSize(1000, 650)

        self.init_ui()

    # Головний інтерфейс

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Бокове меню

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(200)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(16, 24, 16, 20)
        sidebar_layout.setSpacing(10)

        logo = QLabel("FlightFare")
        logo.setObjectName("logo")

        subtitle = QLabel("FLIGHT PRICE ANALYTICS")
        subtitle.setObjectName("sidebarSubtitle")

        sidebar_layout.addWidget(logo)
        sidebar_layout.addWidget(subtitle)
        sidebar_layout.addSpacing(35)

        menu_title = QLabel("МЕНЮ")
        menu_title.setObjectName("sidebarSubtitle")
        sidebar_layout.addWidget(menu_title)

        self.menu_group = QButtonGroup(self)
        self.menu_group.setExclusive(True)

        menu_items = [
            "01   Пошук авіаквитків",
            "02   Порівняння маршрутів",
            "03   Історія пошуку",
            "04   Аналітичні звіти"
        ]

        for index, name in enumerate(menu_items):
            button = QPushButton(name)
            button.setObjectName("navButton")
            button.setCheckable(True)

            self.menu_group.addButton(button, index)
            sidebar_layout.addWidget(button)

            if index == 0:
                button.setChecked(True)

        sidebar_layout.addStretch()

        status = QLabel("●  MongoDB підключено")
        status.setObjectName("sidebarStatus")
        sidebar_layout.addWidget(status)

        version = QLabel("FlightFare / v1.0")
        version.setObjectName("sidebarSubtitle")
        sidebar_layout.addWidget(version)

        main_layout.addWidget(sidebar)

        # Робоча область

        self._ui = QStackedWidget()

        self._ui.addWidget(
            self.scroll_page(self.create_search_tab())
        )

        self._ui.addWidget(
            self.scroll_page(self.create_comparison_tab())
        )

        self._ui.addWidget(
            self.scroll_page(self.create_history_tab())
        )

        self._ui.addWidget(
            self.scroll_page(self.create_reports_tab())
        )

        self.menu_group.idClicked.connect(
            self._ui.setCurrentIndex
        )

        main_layout.addWidget(self._ui, 1)

        self.apply_style()

    # Стилі застосунку

    def apply_style(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #FFFFFF;
                color: #292929;
                font-family: "Segoe UI";
                font-size: 12px;
            }

            QFrame#sidebar {
                background-color: #242424;
                border: none;
            }

            QLabel#logo {
                background: transparent;
                color: #FFFFFF;
                font-size: 28px;
                font-weight: 700;
            }

            QLabel#sidebarSubtitle {
                background: transparent;
                color: #BBBBBB;
                font-size: 10px;
                font-weight: 500;
            }

            QLabel#sidebarStatus {
                background: transparent;
                color: #FFFFFF;
                font-size: 11px;
            }

            QPushButton#navButton {
                background-color: transparent;
                color: #FFFFFF;
                text-align: left;
                border: none;
                border-radius: 6px;
                padding: 13px 10px;
                font-size: 12px;
            }

            QPushButton#navButton:hover {
                background-color: #393939;
            }

            QPushButton#navButton:checked {
                background-color: #FFFFFF;
                color: #242424;
                font-weight: 600;
            }

            QLabel#pageTitle {
                font-size: 22px;
                font-weight: 700;
                color: #242424;
            }

            QLabel#pageSubtitle {
                font-size: 12px;
                color: #666666;
            }

            QLabel#sectionTitle {
                font-size: 15px;
                font-weight: 600;
            }

            QPushButton {
                background-color: #292929;
                color: #FFFFFF;
                border: 1px solid #292929;
                border-radius: 6px;
                padding: 8px 15px;
                font-weight: 500;
            }

            QPushButton:hover {
                background-color: #454545;
            }

            QPushButton:pressed {
                background-color: #151515;
            }

            QPushButton#secondaryButton {
                background-color: #FFFFFF;
                color: #292929;
                border: 1px solid #292929;
            }

            QPushButton#secondaryButton:hover {
                background-color: #292929;
                color: #FFFFFF;
            }

            QComboBox, QDateEdit, QDoubleSpinBox {
                background-color: #FFFFFF;
                color: #292929;
                border: 1px solid #D0D0D0;
                border-radius: 5px;
                padding: 5px 8px;
                min-height: 18px;
            }

            QComboBox:focus,
            QDateEdit:focus,
            QDoubleSpinBox:focus {
                border: 1px solid #292929;
            }

            QComboBox QAbstractItemView {
                background-color: #FFFFFF;
                color: #292929;
                selection-background-color: #292929;
                selection-color: #FFFFFF;
            }

            QFrame#statCard {
                background-color: #FFFFFF;
                border: 1px solid #D0D0D0;
                border-radius: 8px;
            }

            QLabel#statName {
                background: transparent;
                color: #666666;
                font-size: 11px;
            }

            QLabel#statValue {
                background: transparent;
                color: #242424;
                font-size: 18px;
                font-weight: 700;
            }

            QTableWidget {
                background-color: #FFFFFF;
                alternate-background-color: #FAFAFA;
                border: 1px solid #D0D0D0;
                border-radius: 5px;
                gridline-color: #E5E5E5;
                selection-background-color: #292929;
                selection-color: #FFFFFF;
            }

            QHeaderView::section {
                background-color: #292929;
                color: #FFFFFF;
                padding: 9px;
                border: none;
                font-size: 11px;
                font-weight: 600;
            }

            QScrollArea {
                border: none;
                background-color: #FFFFFF;
            }

            QScrollBar:vertical {
                background-color: #FFFFFF;
                width: 9px;
                margin: 0;
            }

            QScrollBar::handle:vertical {
                background-color: #555555;
                border-radius: 4px;
                min-height: 25px;
            }

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0px;
            }

            QScrollBar:horizontal {
                background-color: #FFFFFF;
                height: 9px;
            }

            QScrollBar::handle:horizontal {
                background-color: #555555;
                border-radius: 4px;
                min-width: 25px;
            }

            QScrollBar::add-line:horizontal,
            QScrollBar::sub-line:horizontal {
                width: 0px;
            }

            QSplitter::handle {
                background-color: #D0D0D0;
                height: 4px;
            }

            QCalendarWidget QWidget {
                background-color: #FFFFFF;
                color: #292929;
            }

            QCalendarWidget QToolButton {
                color: #FFFFFF;
                background-color: #292929;
            }

            QCalendarWidget QAbstractItemView {
                selection-background-color: #292929;
                selection-color: #FFFFFF;
            }
        """)

    # Допоміжні методи

    def scroll_page(self, page):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(page)
        return scroll

    def create_page(self, title, subtitle):
        page = QWidget()

        layout = QVBoxLayout(page)
        layout.setContentsMargins(18, 12, 18, 12)
        layout.setSpacing(6)

        title_label = QLabel(title)
        title_label.setObjectName("pageTitle")

        subtitle_label = QLabel(subtitle)
        subtitle_label.setObjectName("pageSubtitle")

        layout.addWidget(title_label)
        layout.addWidget(subtitle_label)
        layout.addSpacing(5)

        return page, layout

    def section_title(self, text):
        label = QLabel(text)
        label.setObjectName("sectionTitle")
        return label

    def airport_box(self):
        box = QComboBox()

        for airport in self.airports:
            code = airport["iata_code"]
            city = airport["city"]

            box.addItem(f"{code} — {city}", code)

        return box

    def date_box(self, year, month, day):
        box = QDateEdit()
        box.setCalendarPopup(True)
        box.setDisplayFormat("dd.MM.yyyy")
        box.setDate(QDate(year, month, day))

        return box

    def get_date(self, box):
        date = box.date()

        return datetime(
            date.year(),
            date.month(),
            date.day()
        )

    def price_box(self, value):
        box = QDoubleSpinBox()
        box.setRange(0, 100000)
        box.setDecimals(2)
        box.setValue(value)
        box.setSuffix(" USD")

        return box

    def create_table(self, headers):
        table = QTableWidget()

        table.setColumnCount(len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.setAlternatingRowColors(True)
        table.setShowGrid(False)

        table.verticalHeader().setVisible(False)
        table.verticalHeader().setDefaultSectionSize(25)

        table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )

        return table

    def button(self, text, method, secondary=False):
        button = QPushButton(text)
        button.clicked.connect(method)

        if secondary:
            button.setObjectName("secondaryButton")

        return button

    def show_error(self, error):
        QMessageBox.warning(self, "Помилка", str(error))

    def fill_table(self, table, rows):
        table.setRowCount(len(rows))

        for row, values in enumerate(rows):
            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))

                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignCenter
                )

                table.setItem(row, column, item)

    # Вкладка пошуку

    def create_search_tab(self):
        page, layout = self.create_page(
            "Пошук авіаквитків",
            "Аналіз історичних цінових спостережень • 2022 рік"
        )

        self.origin = self.airport_box()
        self.destination = self.airport_box()

        self.origin.setCurrentIndex(
            self.origin.findData("DTW")
        )

        self.destination.setCurrentIndex(
            self.destination.findData("LAX")
        )

        self.date_from = self.date_box(2022, 4, 1)
        self.date_to = self.date_box(2022, 10, 31)

        self.min_price = self.price_box(0)
        self.max_price = self.price_box(5000)

        self.sort_box = QComboBox()
        self.sort_box.addItems([
            "Ціна за зростанням",
            "Ціна за спаданням",
            "Дата вильоту"
        ])

        filters = QGridLayout()
        filters.setHorizontalSpacing(12)
        filters.setVerticalSpacing(5)

        fields = [
            ("Аеропорт відправлення", self.origin),
            ("Аеропорт прибуття", self.destination),
            ("Дата вильоту від", self.date_from),
            ("Дата вильоту до", self.date_to),
            ("Мінімальна ціна", self.min_price),
            ("Максимальна ціна", self.max_price),
            ("Сортування", self.sort_box)
        ]

        for i, (name, widget) in enumerate(fields):
            row = (i // 4) * 2
            column = i % 4

            filters.addWidget(
                QLabel(name), row, column
            )

            filters.addWidget(
                widget, row + 1, column
            )

        filters.addWidget(
            self.button("Знайти авіаквитки", self.perform_search),
            3, 3
        )

        for column in range(4):
            filters.setColumnStretch(column, 1)

        layout.addLayout(filters)

        # Статистичні картки

        layout.addWidget(
            self.section_title("Статистичні показники")
        )

        statistics_layout = QGridLayout()
        statistics_layout.setSpacing(8)

        self.stat_labels = {}

        for i, (key, name) in enumerate(self.stat_names.items()):
            card = QFrame()
            card.setObjectName("statCard")

            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(10, 4, 10, 4)
            card_layout.setSpacing(3)

            name_label = QLabel(name)
            name_label.setObjectName("statName")

            value_label = QLabel("—")
            value_label.setObjectName("statValue")

            card_layout.addWidget(name_label)
            card_layout.addWidget(value_label)

            self.stat_labels[key] = value_label

            statistics_layout.addWidget(
                card, i // 3, i % 3
            )

        layout.addLayout(statistics_layout)

        # Графік

        chart_panel = QWidget()
        chart_layout = QVBoxLayout(chart_panel)
        chart_layout.setContentsMargins(0, 0, 0, 0)

        chart_header = QHBoxLayout()

        chart_header.addWidget(
            self.section_title("Візуалізація")
        )

        chart_header.addStretch()

        chart_header.addWidget(
            self.button(
                "Динаміка",
                self.show_charts,
                True
            )
        )

        chart_header.addWidget(
            self.button(
                "Розподіл",
                self.show_distribution,
                True
            )
        )

        chart_layout.addLayout(chart_header)

        self.canvas = FigureCanvasQTAgg(
            self._charts._figure
        )

        self.canvas.setMinimumHeight(200)
        chart_layout.addWidget(self.canvas)

        # Таблиця

        table_panel = QWidget()
        table_layout = QVBoxLayout(table_panel)
        table_layout.setContentsMargins(0, 5, 0, 0)

        table_layout.addWidget(
            self.section_title("Результати пошуку")
        )

        self.results_table = self.create_table([
            "Дата спостереження",
            "Дата вильоту",
            "Базова ціна, USD",
            "Повна ціна, USD"
        ])

        self.results_table.setMinimumHeight(130)
        table_layout.addWidget(self.results_table)

        # Роздільник графіка і таблиці

        splitter = QSplitter(Qt.Orientation.Vertical)

        splitter.addWidget(chart_panel)
        splitter.addWidget(table_panel)

        splitter.setChildrenCollapsible(False)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 2)
        splitter.setSizes([300, 200])

        layout.addWidget(splitter, 1)

        # Кнопки збереження

        buttons = QHBoxLayout()

        buttons.addWidget(
            self.button(
                "Зберегти пошук",
                self.save_search,
                True
            )
        )

        buttons.addWidget(
            self.button(
                "Зберегти звіт",
                self.save_report,
                True
            )
        )

        buttons.addStretch()

        buttons.addWidget(
            self.button(
                "Експорт CSV",
                self.export_results
            )
        )

        layout.addLayout(buttons)

        return page

    # Виконання пошуку

    def perform_search(self):
        try:
            origin = self.origin.currentData()
            destination = self.destination.currentData()

            date_from = self.get_date(self.date_from)
            date_to = self.get_date(self.date_to)

            min_price = self.min_price.value()
            max_price = self.max_price.value()

            if min_price > max_price:
                raise ValueError(
                    "Некоректний діапазон цін"
                )

            results = self._search.search(
                origin, destination,
                date_from, date_to
            )

            results = self._search.filter_prices(
                results, min_price, max_price
            )

            sort_index = self.sort_box.currentIndex()

            if sort_index == 0:
                results = self._search.sort_results(results)

            elif sort_index == 1:
                results = self._search.sort_results(
                    results, "price", True
                )

            else:
                results = self._search.sort_results(
                    results, "flight_date"
                )

            self.results = results

            self.current_search = (
                origin, destination,
                date_from, date_to
            )

            self.current_filters = {
                "min_price": min_price,
                "max_price": max_price
            }

            self.statistics = (
                self._analytics.calculate_statistics(results)
            )

            self.show_results()
            self.show_statistics()
            self.show_charts()

            if not results:
                QMessageBox.information(
                    self,
                    "Пошук",
                    "Записів не знайдено"
                )

        except Exception as error:
            self.results = []
            self.statistics = {}
            self.current_search = None
            self.current_filters = {}

            self.show_results()
            self.show_statistics()
            self.show_charts()
            self.show_error(error)

    def show_results(self):
        rows = []

        for item in self.results:
            rows.append([
                item["snapshot_date"].strftime("%d.%m.%Y"),
                item["flight_date"].strftime("%d.%m.%Y"),
                f'{item["base_fare"]:.2f}',
                f'{item["price"]:.2f}'
            ])

        self.fill_table(self.results_table, rows)

    def show_statistics(self):
        for key, label in self.stat_labels.items():
            value = self.statistics.get(key)

            if value is None:
                text = "0" if key == "count" else "—"

            elif key == "count":
                text = str(value)

            else:
                text = f"${value:.2f}"

            label.setText(text)

    def show_charts(self):
        if not self.results:
            self._charts._figure.clear()
            self.canvas.draw()
            return

        dynamics = self._analytics.analyze_dynamics(
            self.results
        )

        self._charts.plot_dynamics(dynamics)
        self.canvas.draw()

    def show_distribution(self):
        if not self.results:
            return

        self._charts.plot_distribution(self.results)
        self.canvas.draw()

    # Вкладка порівняння маршрутів

    def create_comparison_tab(self):
        page, layout = self.create_page(
            "Порівняння маршрутів",
            "Зіставлення вартості авіаквитків за двома напрямками"
        )

        self.origin1 = self.airport_box()
        self.destination1 = self.airport_box()

        self.origin2 = self.airport_box()
        self.destination2 = self.airport_box()

        self.origin1.setCurrentIndex(
            self.origin1.findData("DTW")
        )

        self.destination1.setCurrentIndex(
            self.destination1.findData("LAX")
        )

        self.origin2.setCurrentIndex(
            self.origin2.findData("JFK")
        )

        self.destination2.setCurrentIndex(
            self.destination2.findData("LAX")
        )

        self.compare_from = self.date_box(2022, 4, 1)
        self.compare_to = self.date_box(2022, 10, 31)

        filters = QGridLayout()
        filters.setSpacing(10)

        filters.addWidget(QLabel("Маршрут 1"), 0, 0)
        filters.addWidget(self.origin1, 0, 1)
        filters.addWidget(self.destination1, 0, 2)

        filters.addWidget(QLabel("Маршрут 2"), 1, 0)
        filters.addWidget(self.origin2, 1, 1)
        filters.addWidget(self.destination2, 1, 2)

        filters.addWidget(QLabel("Період вильоту"), 2, 0)
        filters.addWidget(self.compare_from, 2, 1)
        filters.addWidget(self.compare_to, 2, 2)

        filters.addWidget(
            self.button(
                "Порівняти маршрути",
                self.compare_routes
            ),
            3, 1, 1, 2
        )

        layout.addLayout(filters)

        layout.addWidget(
            self.section_title("Порівняльна статистика")
        )

        self.comparison_table = self.create_table([
            "Показник",
            "Маршрут 1",
            "Маршрут 2"
        ])

        self.comparison_table.setMinimumHeight(190)

        layout.addWidget(self.comparison_table)

        self.comparison_canvas = FigureCanvasQTAgg(
            self._comparison_charts._figure
        )

        self.comparison_canvas.setMinimumHeight(220)

        layout.addWidget(self.comparison_canvas, 1)

        return page

    def compare_routes(self):
        try:
            origin1 = self.origin1.currentData()
            destination1 = self.destination1.currentData()

            origin2 = self.origin2.currentData()
            destination2 = self.destination2.currentData()

            date_from = self.get_date(self.compare_from)
            date_to = self.get_date(self.compare_to)

            results1 = self._search.search(
                origin1, destination1,
                date_from, date_to
            )

            results2 = self._search.search(
                origin2, destination2,
                date_from, date_to
            )

            if not results1 or not results2:
                raise ValueError(
                    "Недостатньо даних для порівняння"
                )

            statistics = self._analytics.compare_routes(
                results1, results2
            )

            route1 = f"{origin1}-{destination1}"
            route2 = f"{origin2}-{destination2}"

            self.comparison_table.setHorizontalHeaderLabels([
                "Показник", route1, route2
            ])

            rows = []

            for key, name in self.stat_names.items():
                value1 = statistics["route1"][key]
                value2 = statistics["route2"][key]

                if key == "count":
                    rows.append([
                        name, str(value1), str(value2)
                    ])

                else:
                    rows.append([
                        name,
                        f"{value1:.2f} USD",
                        f"{value2:.2f} USD"
                    ])

            self.fill_table(
                self.comparison_table, rows
            )

            self._comparison_charts.plot_comparison(
                [route1, route2], statistics
            )

            self.comparison_canvas.draw()

        except Exception as error:
            self.comparison_table.setRowCount(0)

            self._comparison_charts._figure.clear()
            self.comparison_canvas.draw()

            self.show_error(error)

    # Вкладка історії пошуку

    def create_history_tab(self):
        page, layout = self.create_page(
            "Історія пошуку",
            "Перегляд та керування збереженими пошуковими запитами"
        )

        self.history_table = self.create_table([
            "Звідки",
            "Куди",
            "Дата від",
            "Дата до",
            "Дата створення"
        ])

        layout.addWidget(self.history_table, 1)

        buttons = QHBoxLayout()

        buttons.addWidget(
            self.button(
                "Оновити",
                self.refresh_history,
                True
            )
        )

        buttons.addWidget(
            self.button(
                "Видалити",
                self.delete_search,
                True
            )
        )

        buttons.addStretch()

        buttons.addWidget(
            self.button(
                "Повторити пошук",
                self.repeat_search
            )
        )

        layout.addLayout(buttons)

        self.refresh_history()

        return page

    def save_search(self):
        if not self.results or self.current_search is None:
            self.show_error("Спочатку виконайте пошук")
            return

        try:
            self._reports.save_search(
                *self.current_search
            )

            self.refresh_history()

            QMessageBox.information(
                self,
                "Збереження",
                "Пошук успішно збережено"
            )

        except Exception as error:
            self.show_error(error)

    def refresh_history(self):
        try:
            self.saved_searches = (
                self._reports.get_saved_searches()
            )

            rows = []

            for item in self.saved_searches:
                rows.append([
                    item["origin"],
                    item["destination"],
                    item["period_from"].strftime("%d.%m.%Y"),
                    item["period_to"].strftime("%d.%m.%Y"),
                    item["created_at"].strftime("%d.%m.%Y %H:%M")
                ])

            self.fill_table(self.history_table, rows)

        except Exception as error:
            self.show_error(error)

    def repeat_search(self):
        row = self.history_table.currentRow()

        if row < 0:
            self.show_error("Оберіть пошуковий запит")
            return

        item = self.saved_searches[row]

        self.origin.setCurrentIndex(
            self.origin.findData(item["origin"])
        )

        self.destination.setCurrentIndex(
            self.destination.findData(item["destination"])
        )

        date_from = item["period_from"]
        date_to = item["period_to"]

        self.date_from.setDate(QDate(
            date_from.year,
            date_from.month,
            date_from.day
        ))

        self.date_to.setDate(QDate(
            date_to.year,
            date_to.month,
            date_to.day
        ))

        self.min_price.setValue(0)
        self.max_price.setValue(100000)
        self.sort_box.setCurrentIndex(0)

        self._ui.setCurrentIndex(0)
        self.menu_group.button(0).setChecked(True)

        self.perform_search()

    def delete_search(self):
        row = self.history_table.currentRow()

        if row < 0:
            self.show_error("Оберіть пошуковий запит")
            return

        answer = QMessageBox.question(
            self,
            "Видалення",
            "Видалити пошук та пов'язані з ним звіти?"
        )

        if answer == QMessageBox.StandardButton.Yes:
            try:
                self._reports.delete_search(
                    self.saved_searches[row]["_id"]
                )

                self.refresh_history()
                self.refresh_reports()

            except Exception as error:
                self.show_error(error)

    # Вкладка аналітичних звітів

    def create_reports_tab(self):
        page, layout = self.create_page(
            "Аналітичні звіти",
            "Збережені результати статистичного аналізу"
        )

        self.reports_table = self.create_table([
            "Маршрут",
            "Тип звіту",
            "Дата створення",
            "Кількість",
            "Середня, USD",
            "Мінімум, USD",
            "Максимум, USD"
        ])

        layout.addWidget(self.reports_table, 1)

        buttons = QHBoxLayout()

        buttons.addWidget(
            self.button(
                "Оновити",
                self.refresh_reports,
                True
            )
        )

        buttons.addStretch()

        buttons.addWidget(
            self.button(
                "Експорт звітів",
                self.export_reports
            )
        )

        layout.addLayout(buttons)

        self.refresh_reports()

        return page

    def save_report(self):
        if not self.statistics or self.current_search is None:
            self.show_error("Спочатку виконайте пошук")
            return

        try:
            search_id = self._reports.save_search(
                *self.current_search
            )

            parameters = {
                "origin": self.current_search[0],
                "destination": self.current_search[1],
                "currency": "USD",
                "filters": self.current_filters.copy()
            }

            for key, value in self.statistics.items():
                if key == "count":
                    parameters[key] = int(value)
                else:
                    parameters[key] = float(value)

            self._reports.save_report(
                search_id,
                "Статистичний аналіз",
                parameters
            )

            self.refresh_history()
            self.refresh_reports()

            QMessageBox.information(
                self,
                "Збереження",
                "Звіт успішно збережено"
            )

        except Exception as error:
            self.show_error(error)

    def refresh_reports(self):
        try:
            self.saved_reports = (
                self._reports.get_reports()
            )

            rows = []

            for item in self.saved_reports:
                params = item["parameters"]

                route = (
                    f'{params.get("origin", "")}-'
                    f'{params.get("destination", "")}'
                )

                rows.append([
                    route,
                    item["report_type"],
                    item["created_at"].strftime("%d.%m.%Y %H:%M"),
                    params.get("count", ""),
                    params.get("mean", ""),
                    params.get("min", ""),
                    params.get("max", "")
                ])

            self.fill_table(self.reports_table, rows)

        except Exception as error:
            self.show_error(error)

    # Експорт результатів

    def export_results(self):
        if not self.results:
            self.show_error("Немає даних для експорту")
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Збереження результатів",
            "flight_results.csv",
            "CSV Files (*.csv)"
        )

        if file_path:
            try:
                self._reports.export_csv(
                    self.results, file_path
                )

                QMessageBox.information(
                    self,
                    "Експорт",
                    "Файл успішно збережено"
                )

            except Exception as error:
                self.show_error(error)

    def export_reports(self):
        if not self.saved_reports:
            self.show_error("Немає звітів для експорту")
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Збереження звітів",
            "analysis_reports.csv",
            "CSV Files (*.csv)"
        )

        if file_path:
            try:
                data = []

                for report in self.saved_reports:
                    document = {
                        "report_type": report["report_type"],
                        "created_at": report["created_at"]
                    }

                    document.update(report["parameters"])
                    data.append(document)

                self._reports.export_csv(data, file_path)

                QMessageBox.information(
                    self,
                    "Експорт",
                    "Звіти успішно експортовано"
                )

            except Exception as error:
                self.show_error(error)