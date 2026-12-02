from database import db
from triggers import before_insert_price, after_import, after_delete_search
from bson import ObjectId
from datetime import datetime, timezone

now = datetime.now(timezone.utc)

# Тестові ідентифікатори
price_id = ObjectId()
route_id = ObjectId()
source_id = ObjectId()
batch_id = ObjectId()
search_id = ObjectId()
report_id = ObjectId()

try:
    # ТЕСТ 1. Перевірка цін
    print("\nТест 1. Перевірка цін")

    price_data = {
        "_id": price_id,
        "route_id": route_id,
        "month": "2026-11",
        "observations": 25,
        "median": 120.0,
        "p10": 80.0,
        "min_price": 50.0,
        "currency": "EUR"
    }

    before_insert_price(price_data)
    assert db.monthly_price_statistics.find_one(
        {"_id": price_id}
    ) is not None

    print("Коректні дані успішно додано")

    invalid_data = price_data.copy()
    invalid_data["_id"] = ObjectId()
    invalid_data["min_price"] = -50.0

    try:
        before_insert_price(invalid_data)
    except ValueError as e:
        print("Некоректні дані відхилено:", e)
    else:
        db.monthly_price_statistics.delete_one(
            {"_id": invalid_data["_id"]}
        )
        raise AssertionError("Тригер не спрацював")

    # ТЕСТ 2. Оновлення інформації про імпорт
    print("\nТест 2. Оновлення статусу імпорту")

    db.import_batches.insert_one({
        "_id": batch_id,
        "source_id": source_id,
        "file_name": "test.csv",
        "import_date": now,
        "records_count": 0,
        "status": "pending"
    })

    after_import(batch_id, 25)

    batch = db.import_batches.find_one({"_id": batch_id})

    assert batch["status"] == "completed"
    assert batch["records_count"] == 25

    print("Статус імпорту:", batch["status"])
    print("Кількість записів:", batch["records_count"])

    # ТЕСТ 3. Каскадне видалення
    print("\nТест 3. Каскадне видалення")

    db.saved_searches.insert_one({
        "_id": search_id,
        "origin": "Warsaw",
        "destination": "London",
        "period_from": now,
        "period_to": now,
        "created_at": now
    })

    db.analysis_reports.insert_one({
        "_id": report_id,
        "search_id": search_id,
        "report_type": "price_analysis",
        "created_at": now,
        "parameters": {}
    })

    after_delete_search(search_id)

    search = db.saved_searches.find_one({"_id": search_id})
    report = db.analysis_reports.find_one({"_id": report_id})

    assert search is None
    assert report is None

    print("Збережений пошук видалено")
    print("Пов'язаний звіт автоматично видалено")

    print("\nУсі тригери успішно протестовано!")

finally:
    # Очищення тестових даних
    db.monthly_price_statistics.delete_one({"_id": price_id})
    db.import_batches.delete_one({"_id": batch_id})
    db.analysis_reports.delete_one({"_id": report_id})
    db.saved_searches.delete_one({"_id": search_id})

    print("Тестові дані очищено")