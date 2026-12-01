import math
from datetime import date

class ProgressTracker:
    def __init__(self):
        self.records = {}

    def add_entry(self, client_id, weight, notes=""):
        client_id = str(client_id).strip()
        weight = float(weight)

        if not client_id:
            raise ValueError("Client ID is required.")
        if not math.isfinite(weight) or weight <= 0:
            raise ValueError("Weight must be above zero.")

        entry = {
            "date": date.today().isoformat(),
            "weight": weight,
            "notes": str(notes).strip()
        }
        self.records.setdefault(client_id, []).append(entry)

    def get_entries(self, client_id):
        return list(self.records.get(str(client_id), []))

    def remove_entries(self, client_id):
        return self.records.pop(str(client_id), [])
