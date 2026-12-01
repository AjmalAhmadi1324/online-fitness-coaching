import json
from pathlib import Path
from client import Client


class ClientManager:
    def __init__(self, filename="clients.json"):
        self.filename = Path(filename)
        self.clients = {}
        self.load()

    def add_client(self, client_id, name, age, goal, weight):
        client_id = str(client_id).strip()

        if name is None:
            raise ValueError("Name is required.")

        name = str(name).strip()
        goal = str(goal).strip()
        age = int(age)
        weight = float(weight)

        if not client_id:
            raise ValueError("Client ID is required.")
        if client_id in self.clients:
            raise ValueError("Client ID already exists.")
        if not name or not goal:
            raise ValueError("Name and goal are required.")
        if age <= 0 or weight <= 0:
            raise ValueError("Age and weight must be above zero.")

        client = Client(client_id, name, age, goal, weight)
        self.clients[client_id] = client
        self.save()
        return client

    def get_client(self, client_id):
        return self.clients.get(str(client_id))

    def list_clients(self):
        return list(self.clients.values())

    def search_clients(self, term):
        term = str(term).strip().lower()

        if term == "":
            return self.list_clients()

        return [
            c for c in self.clients.values()
            if term in c.name.lower()
        ]

    def sort_clients_by_name(self):
        return self.merge_sort(self.list_clients())

    def merge_sort(self, items):
        if len(items) <= 1:
            return items

        middle = len(items) // 2
        left = self.merge_sort(items[:middle])
        right = self.merge_sort(items[middle:])

        result = []
        i = j = 0

        while i < len(left) and j < len(right):
            if left[i].name.lower() <= right[j].name.lower():
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1

        result.extend(left[i:])
        result.extend(right[j:])
        return result

    def remove_client(self, client_id):
        removed = self.clients.pop(str(client_id), None)

        if removed is not None:
            self.save()
            return True

        return False

    def save(self):
        self.filename.write_text(
            json.dumps(
                [c.to_dict() for c in self.clients.values()],
                indent=2
            ),
            encoding="utf-8"
        )

    def load(self):
        if self.filename.exists():
            try:
                data = json.loads(
                    self.filename.read_text(encoding="utf-8")
                )

                self.clients = {
                    item["client_id"]: Client(
                        item["client_id"],
                        item["name"],
                        item["age"],
                        item["goal"],
                        item["weight"]
                    )
                    for item in data
                }

            except (ValueError, KeyError, TypeError):
                self.clients = {}