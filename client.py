class Client:
    def __init__(self, client_id, name, age, goal, weight):
        self.client_id = str(client_id)
        self.name = str(name)
        self.age = int(age)
        self.goal = str(goal)
        self.weight = float(weight)

    def __str__(self):
        return (
            f"Client ID: {self.client_id}\n"
            f"Name: {self.name}\n"
            f"Age: {self.age}\n"
            f"Goal: {self.goal}\n"
            f"Weight: {self.weight:.1f} kg"
        )

    def to_dict(self):
        return {
            "client_id": self.client_id,
            "name": self.name,
            "age": self.age,
            "goal": self.goal,
            "weight": self.weight
        }
