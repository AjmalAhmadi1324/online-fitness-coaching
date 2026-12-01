import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

from client_manager import ClientManager
from coaching import CoachingPlanManager
from progress import ProgressTracker


class OnlineCoachingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Online Fitness Coaching")
        self.root.geometry("1050x650")
        self.root.minsize(850, 550)

        self.clients = ClientManager()
        self.plans = CoachingPlanManager()
        self.progress = ProgressTracker()

        self._build_style()
        self._build_interface()
        self.refresh_clients()

    def _build_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Title.TLabel", font=("Segoe UI", 21, "bold"))
        style.configure("Subtitle.TLabel", font=("Segoe UI", 10))
        style.configure("Treeview", rowheight=30, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        style.configure("Action.TButton", padding=(10, 7))

    def _build_interface(self):
        outer = ttk.Frame(self.root, padding=18)
        outer.pack(fill="both", expand=True)

        header = ttk.Frame(outer)
        header.pack(fill="x", pady=(0, 16))
        ttk.Label(header, text="Online Fitness Coaching", style="Title.TLabel").pack(anchor="w")
        ttk.Label(header, text="Manage clients, coaching plans and progress", style="Subtitle.TLabel").pack(anchor="w", pady=(3, 0))

        toolbar = ttk.Frame(outer)
        toolbar.pack(fill="x", pady=(0, 12))
        ttk.Button(toolbar, text="Add client", style="Action.TButton", command=self.add_client).pack(side="left", padx=(0, 7))
        ttk.Button(toolbar, text="Assign plan", style="Action.TButton", command=self.assign_plan).pack(side="left", padx=7)
        ttk.Button(toolbar, text="Record progress", style="Action.TButton", command=self.record_progress).pack(side="left", padx=7)
        ttk.Button(toolbar, text="View details", style="Action.TButton", command=self.view_details).pack(side="left", padx=7)
        ttk.Button(toolbar, text="Delete client", style="Action.TButton", command=self.delete_client).pack(side="left", padx=7)

        search_row = ttk.Frame(outer)
        search_row.pack(fill="x", pady=(0, 10))
        ttk.Label(search_row, text="Search by client name:").pack(side="left")
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_row, textvariable=self.search_var, width=30)
        search_entry.pack(side="left", padx=8)
        search_entry.bind("<KeyRelease>", lambda _event: self.refresh_clients())
        ttk.Button(search_row, text="Clear", command=self.clear_search).pack(side="left", padx=3)
        ttk.Button(search_row, text="Sort A–Z", command=self.sort_clients).pack(side="right")
        ttk.Button(search_row, text="Show all", command=self.refresh_clients).pack(side="right", padx=7)

        table_frame = ttk.Frame(outer)
        table_frame.pack(fill="both", expand=True)
        columns = ("id", "name", "age", "goal", "weight")
        self.table = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")
        headings = {"id": "Client ID", "name": "Name", "age": "Age", "goal": "Fitness goal", "weight": "Weight (kg)"}
        widths = {"id": 110, "name": 190, "age": 70, "goal": 390, "weight": 120}
        for column in columns:
            self.table.heading(column, text=headings[column])
            self.table.column(column, width=widths[column], anchor="w")
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.table.bind("<Double-1>", lambda _event: self.view_details())

        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(outer, textvariable=self.status_var, relief="sunken", anchor="w", padding=6).pack(fill="x", pady=(12, 0))

    def selected_client_id(self):
        selected = self.table.selection()
        if not selected:
            messagebox.showwarning("Select a client", "Please select a client from the table first.")
            return None
        return self.table.item(selected[0], "values")[0]

    def refresh_clients(self, items=None):
        if items is None:
            items = self.clients.search_clients(self.search_var.get())
        self.table.delete(*self.table.get_children())
        for client in items:
            self.table.insert("", "end", values=(client.client_id, client.name, client.age, client.goal, f"{client.weight:.1f}"))
        self.status_var.set(f"Showing {len(items)} client(s)")

    def clear_search(self):
        self.search_var.set("")
        self.refresh_clients()

    def sort_clients(self):
        self.search_var.set("")
        self.refresh_clients(self.clients.sort_clients_by_name())
        self.status_var.set("Clients sorted alphabetically by name")

    def add_client(self):
        client_id = simpledialog.askstring("Add client", "Client ID:", parent=self.root)
        if client_id is None:
            return
        name = simpledialog.askstring("Add client", "Full name:", parent=self.root)
        if name is None:
            return
        age = simpledialog.askinteger("Add client", "Age:", parent=self.root, minvalue=1)
        if age is None:
            return
        goal = simpledialog.askstring("Add client", "Fitness goal:", parent=self.root)
        if goal is None:
            return
        weight = simpledialog.askfloat("Add client", "Weight in kg:", parent=self.root, minvalue=0.1)
        if weight is None:
            return
        try:
            self.clients.add_client(client_id, name, age, goal, weight)
            self.clear_search()
            messagebox.showinfo("Client added", f"{name} has been added successfully.")
        except (ValueError, TypeError) as error:
            messagebox.showerror("Could not add client", str(error))

    def assign_plan(self):
        client_id = self.selected_client_id()
        if client_id is None:
            return
        workout = simpledialog.askstring("Assign coaching plan", "Workout plan:", parent=self.root)
        if workout is None:
            return
        calories = simpledialog.askinteger("Assign coaching plan", "Daily calorie target:", parent=self.root, minvalue=1)
        if calories is None:
            return
        protein = simpledialog.askinteger("Assign coaching plan", "Daily protein target (grams):", parent=self.root, minvalue=1)
        if protein is None:
            return
        try:
            self.plans.assign_plan(client_id, workout, calories, protein)
            messagebox.showinfo("Plan saved", "The coaching plan has been assigned.")
        except (ValueError, TypeError) as error:
            messagebox.showerror("Could not assign plan", str(error))

    def record_progress(self):
        client_id = self.selected_client_id()
        if client_id is None:
            return
        weight = simpledialog.askfloat("Record progress", "Current weight in kg:", parent=self.root, minvalue=0.1)
        if weight is None:
            return
        notes = simpledialog.askstring("Record progress", "Progress notes (optional):", parent=self.root)
        if notes is None:
            notes = ""
        try:
            self.progress.add_entry(client_id, weight, notes)
            messagebox.showinfo("Progress saved", "The progress entry has been recorded.")
        except (ValueError, TypeError) as error:
            messagebox.showerror("Could not record progress", str(error))

    def view_details(self):
        client_id = self.selected_client_id()
        if client_id is None:
            return
        client = self.clients.get_client(client_id)
        if client is None:
            messagebox.showerror("Client not found", "This client could not be found.")
            return
        plan = self.plans.get_plan(client_id)
        entries = self.progress.get_entries(client_id)
        plan_text = "No plan assigned"
        if plan:
            plan_text = (f"Workout: {plan['workout']}\nDaily calories: {plan['calories']} kcal\n"
                         f"Daily protein: {plan['protein']} g")
        progress_text = "No progress recorded"
        if entries:
            progress_text = "\n".join(
                f"{entry['date']} — {entry['weight']:.1f} kg — {entry['notes']}" for entry in entries
            )
        details = (f"Client ID: {client.client_id}\nName: {client.name}\nAge: {client.age}\n"
                   f"Fitness goal: {client.goal}\nCurrent weight: {client.weight:.1f} kg\n\n"
                   f"COACHING PLAN\n{plan_text}\n\nPROGRESS\n{progress_text}")
        messagebox.showinfo(f"Client details — {client.name}", details)

    def delete_client(self):
        client_id = self.selected_client_id()
        if client_id is None:
            return
        client = self.clients.get_client(client_id)
        if client and messagebox.askyesno("Delete client", f"Delete {client.name}? This cannot be undone."):
            self.clients.remove_client(client_id)
            self.plans.remove_plan(client_id)
            self.progress.remove_entries(client_id)
            self.refresh_clients()
            messagebox.showinfo("Client deleted", "The client has been deleted.")


def main():
    root = tk.Tk()
    OnlineCoachingApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
