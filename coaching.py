class CoachingPlanManager:
    def __init__(self):
        self.plans = {}

    def assign_plan(self, client_id, workout, calories, protein):
        client_id = str(client_id).strip()
        workout = str(workout).strip()
        calories = int(calories)
        protein = int(protein)

        if not client_id or not workout:
            raise ValueError("Client ID and workout plan are required.")
        if calories <= 0 or protein <= 0:
            raise ValueError("Calories and protein must be above zero.")

        self.plans[client_id] = {
            "workout": workout,
            "calories": calories,
            "protein": protein
        }

    def get_plan(self, client_id):
        return self.plans.get(str(client_id))

    def remove_plan(self, client_id):
        return self.plans.pop(str(client_id), None)
