import pandas as pd
from pathlib import Path
from database import db

file_path = Path(__file__).parent / "data" / "flight_prices.csv"

df = pd.read_csv(file_path)

df = df.dropna()
df = df.drop_duplicates()

df = df[
    (df["totalFare"] > 0) &
    (df["baseFare"] >= 0)
].copy()

df["searchDate"] = pd.to_datetime(df["searchDate"])
df["flightDate"] = pd.to_datetime(df["flightDate"])

df["month"] = df["flightDate"].dt.strftime("%Y-%m")
df["currency"] = "USD"

airports = set(df["startingAirport"]) | set(df["destinationAirport"])

routes = df[
    ["startingAirport", "destinationAirport"]
].drop_duplicates()

print("Кількість записів:", len(df))
print("Кількість аеропортів:", len(airports))
print("Кількість маршрутів:", len(routes))
print("Мінімальна ціна:", df["totalFare"].min())
print("Максимальна ціна:", df["totalFare"].max())
print("Валюта: USD")

print("\nПерші 5 записів:")
print(df.head())
# Довідкова інформація про аеропорти
airport_info = {
    "ATL": ("Hartsfield-Jackson International", "Atlanta"),
    "BOS": ("Logan International", "Boston"),
    "CLT": ("Charlotte Douglas International", "Charlotte"),
    "DEN": ("Denver International", "Denver"),
    "DFW": ("Dallas/Fort Worth International", "Dallas"),
    "DTW": ("Detroit Metropolitan", "Detroit"),
    "EWR": ("Newark Liberty International", "Newark"),
    "IAD": ("Washington Dulles International", "Washington"),
    "JFK": ("John F. Kennedy International", "New York"),
    "LAX": ("Los Angeles International", "Los Angeles"),
    "LGA": ("LaGuardia", "New York"),
    "MIA": ("Miami International", "Miami"),
    "OAK": ("Oakland International", "Oakland"),
    "ORD": ("O'Hare International", "Chicago"),
    "PHL": ("Philadelphia International", "Philadelphia"),
    "SFO": ("San Francisco International", "San Francisco")
}

# Заповнення колекції airports
airport_ids = {}

for code in sorted(airports):
    name, city = airport_info[code]

    db.airports.update_one(
        {"iata_code": code},
        {"$set": {
            "iata_code": code,
            "name": name,
            "city": city,
            "country": "USA"
        }},
        upsert=True
    )

    airport = db.airports.find_one({"iata_code": code})
    airport_ids[code] = airport["_id"]

print("\nКолекцію airports заповнено")
print("Кількість документів:", db.airports.count_documents({}))
# Заповнення колекції routes
route_ids = {}

for row in routes.itertuples(index=False):
    origin = row.startingAirport
    destination = row.destinationAirport

    db.routes.update_one(
        {
            "origin_airport_id": airport_ids[origin],
            "destination_airport_id": airport_ids[destination]
        },
        {"$set": {
            "route_code": f"{origin}-{destination}"
        }},
        upsert=True
    )

    route = db.routes.find_one({
        "origin_airport_id": airport_ids[origin],
        "destination_airport_id": airport_ids[destination]
    })

    route_ids[(origin, destination)] = route["_id"]

print("\nКолекцію routes заповнено")
print("Кількість документів:", db.routes.count_documents({}))
# Заповнення колекції dataset_sources
db.dataset_sources.update_one(
    {"name": "Flight Prices"},
    {"$set": {
        "name": "Flight Prices",
        "format": "CSV",
        "source_url": "https://www.kaggle.com/datasets/dilwong/flightprices",
        "license": "CC BY 4.0"
    }},
    upsert=True
)

source = db.dataset_sources.find_one(
    {"name": "Flight Prices"}
)

source_id = source["_id"]

print("\nКолекцію dataset_sources заповнено")
print("Кількість документів:", db.dataset_sources.count_documents({}))
from datetime import datetime, timezone

# Реєстрація процесу імпорту
batch = db.import_batches.find_one_and_update(
    {
        "source_id": source_id,
        "file_name": "flight_prices.csv"
    },
    {
        "$setOnInsert": {
            "import_date": datetime.now(timezone.utc),
            "records_count": 0,
            "status": "processing"
        }
    },
    upsert=True,
    return_document=True
)

batch_id = batch["_id"]

print("\nКолекцію import_batches заповнено")
print("Кількість документів:", db.import_batches.count_documents({}))
print("Статус імпорту:", batch["status"])
# Заповнення колекції daily_price_snapshots
documents = []

for row in df.itertuples(index=False):
    document = {
        "route_id": route_ids[
            (row.startingAirport, row.destinationAirport)
        ],
        "import_batch_id": batch_id,
        "flight_id": row.legId,
        "snapshot_date": row.searchDate.to_pydatetime(),
        "flight_date": row.flightDate.to_pydatetime(),
        "base_fare": float(row.baseFare),
        "price": float(row.totalFare),
        "currency": "USD"
    }

    documents.append(document)

# Очищення записів поточного імпорту
db.daily_price_snapshots.delete_many({
    "import_batch_id": batch_id
})

# Пакетне додавання документів
batch_size = 10000

for i in range(0, len(documents), batch_size):
    db.daily_price_snapshots.insert_many(
        documents[i:i + batch_size]
    )

    print("Імпортовано:", min(i + batch_size, len(documents)))

print("\nКолекцію daily_price_snapshots заповнено")
print("Кількість документів:",
      db.daily_price_snapshots.count_documents({}))
from triggers import before_insert_price, after_import

# Групування даних за маршрутами та місяцями
statistics = df.groupby([
    "startingAirport",
    "destinationAirport",
    "month"
])["totalFare"].agg(
    observations="count",
    median="median",
    p10=lambda x: x.quantile(0.1),
    min_price="min"
).reset_index()

# Видалення попередньої статистики поточного імпорту
db.monthly_price_statistics.delete_many({
    "import_batch_id": batch_id
})

# Заповнення колекції monthly_price_statistics
for row in statistics.itertuples(index=False):
    document = {
        "route_id": route_ids[
            (row.startingAirport, row.destinationAirport)
        ],
        "import_batch_id": batch_id,
        "month": row.month,
        "observations": int(row.observations),
        "median": round(float(row.median), 2),
        "p10": round(float(row.p10), 2),
        "min_price": round(float(row.min_price), 2),
        "currency": "USD"
    }

    before_insert_price(document)

print("\nКолекцію monthly_price_statistics заповнено")
print("Кількість документів:",
      db.monthly_price_statistics.count_documents({}))

# Завершення імпорту
records_count = db.daily_price_snapshots.count_documents({
    "import_batch_id": batch_id
})

after_import(batch_id, records_count)

batch = db.import_batches.find_one({"_id": batch_id})

print("\nІмпорт успішно завершено!")
print("Статус імпорту:", batch["status"])
print("Кількість імпортованих записів:", batch["records_count"])