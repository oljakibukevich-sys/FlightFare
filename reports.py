from datetime import datetime, timezone
import pandas as pd
from triggers import after_delete_search


class ReportManager:
    def __init__(self, database):
        self._database = database
        self._db = database._db

    def save_search(self, origin, destination, date_from, date_to):
        document = {
            "origin": origin,
            "destination": destination,
            "period_from": date_from,
            "period_to": date_to,
            "created_at": datetime.now(timezone.utc)
        }

        result = self._db.saved_searches.insert_one(document)
        return result.inserted_id

    def get_saved_searches(self):
        return list(
            self._db.saved_searches.find().sort("created_at", -1)
        )

    def delete_search(self, search_id):
        after_delete_search(search_id)

    def save_report(self, search_id, report_type, parameters):
        document = {
            "search_id": search_id,
            "report_type": report_type,
            "created_at": datetime.now(timezone.utc),
            "parameters": parameters
        }

        result = self._db.analysis_reports.insert_one(document)
        return result.inserted_id

    def get_reports(self):
        return list(
            self._db.analysis_reports.find().sort("created_at", -1)
        )

    def export_csv(self, results, file_path):
        data = pd.DataFrame(results)

        data = data.drop(
            columns=["_id", "route_id", "import_batch_id"],
            errors="ignore"
        )

        data.to_csv(
            file_path,
            index=False,
            sep=";",
            decimal=",",
            encoding="utf-8-sig"
)
