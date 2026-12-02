from database import db

def before_insert_price(data):
    if data["min_price"] <= 0:
        raise ValueError("Ціна повинна бути більшою за 0")
    if not data["min_price"] <= data["p10"] <= data["median"]:
        raise ValueError("Некоректні статистичні показники")
    if data["observations"] <= 0:
        raise ValueError("Некоректна кількість спостережень")
    return db.monthly_price_statistics.insert_one(data)

def after_import(batch_id, records_count):
    db.import_batches.update_one(
        {"_id": batch_id},
        {"$set": {
            "records_count": records_count,
            "status": "completed"
        }}
    )

def after_delete_search(search_id):
    result = db.saved_searches.delete_one(
        {"_id": search_id}
    )
    if result.deleted_count > 0:
        db.analysis_reports.delete_many(
            {"search_id": search_id}
        )