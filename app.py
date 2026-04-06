from flask import Flask, render_template, request, jsonify, send_file
from datetime import datetime
from collections import defaultdict
import io, csv

app = Flask(__name__)

# ──────────────────────────────────────────────
#  YOUR ORIGINAL CODE — untouched (no input/print)
# ──────────────────────────────────────────────

class User:
    def __init__(self, name):
        self.name = name
        self.balance = 0.0
        self.debts = defaultdict(float)

    def add_debt(self, creditor, amount):
        self.debts[creditor] += amount

    def settle_debt(self, creditor, amount):
        if creditor in self.debts:
            self.debts[creditor] -= amount
            if self.debts[creditor] <= 0:
                del self.debts[creditor]


class ExpenseTracker:
    def __init__(self):
        self.users = {}
        self.expenses = []
        self.currencies = {"USD": 0.013, "EUR": 0.011, "INR": 1}

    def add_user(self, user_name):
        if user_name not in self.users:
            self.users[user_name] = User(user_name)
            return True, f"User '{user_name}' added."
        return False, f"User '{user_name}' already exists."

    def add_expense(self, payer_name, amount_in_inr, participants, split_ratio=None):
        if payer_name not in self.users:
            return False, f"User '{payer_name}' does not exist."
        for participant in participants:
            if participant not in self.users:
                return False, f"User '{participant}' does not exist."

        amount_in_base = self.convert_currency(amount_in_inr, "INR", "USD")

        if split_ratio:
            total_ratio = sum(split_ratio)
            splits = [amount_in_base * (r / total_ratio) for r in split_ratio]
        else:
            split_amount = amount_in_base / len(participants)
            splits = [split_amount] * len(participants)

        for participant, split_amount in zip(participants, splits):
            if participant != payer_name:
                self.users[participant].add_debt(payer_name, split_amount)
                self.users[payer_name].balance += split_amount
                self.users[participant].balance -= split_amount

        self.expenses.append({
            "payer": payer_name,
            "amount": amount_in_inr,
            "currency": "INR",
            "participants": participants,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M")
        })
        return True, "Expense added."

    def convert_currency(self, amount, from_currency, to_currency):
        if from_currency in self.currencies and to_currency in self.currencies:
            base_amount = amount / self.currencies[from_currency]
            return base_amount * self.currencies[to_currency]
        return amount

    def get_balances(self, view_currency="INR"):
        if view_currency not in self.currencies:
            view_currency = "INR"
        balances = []
        for user in self.users.values():
            converted = self.convert_currency(user.balance, "USD", view_currency)
            balances.append({"name": user.name, "balance": round(converted, 2)})
        return balances

    def get_debts(self, view_currency="INR"):
        if view_currency not in self.currencies:
            view_currency = "INR"
        debts = []
        for user in self.users.values():
            for creditor, amount in user.debts.items():
                converted = self.convert_currency(amount, "USD", view_currency)
                if converted > 0.001:
                    debts.append({
                        "from": user.name,
                        "to": creditor,
                        "amount": round(converted, 2)
                    })
        return debts

    def partial_payment(self, debtor, creditor, amount_in_inr):
        amount = self.convert_currency(amount_in_inr, "INR", "USD")
        if debtor in self.users and creditor in self.users[debtor].debts:
            self.users[debtor].settle_debt(creditor, amount)
            self.users[debtor].balance += amount
            self.users[creditor].balance -= amount
            return True, f"Partial payment of ₹{amount_in_inr} recorded."
        return False, f"No outstanding debt from {debtor} to {creditor}."

    def export_csv(self):
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["Date", "Payer", "Amount (INR)", "Currency", "Participants"])
        for expense in self.expenses:
            writer.writerow([
                expense["date"],
                expense["payer"],
                expense["amount"],
                expense["currency"],
                ", ".join(expense["participants"])
            ])
        output.seek(0)
        return output


# ──────────────────────────────────────────────
#  ONE GLOBAL TRACKER INSTANCE (in-memory)
# ──────────────────────────────────────────────
tracker = ExpenseTracker()


# ──────────────────────────────────────────────
#  FLASK ROUTES — just connect HTML to your code
# ──────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/state")
def state():
    """Return full current state to the frontend."""
    currency = request.args.get("currency", "INR")
    return jsonify({
        "users":    list(tracker.users.keys()),
        "expenses": tracker.expenses,
        "balances": tracker.get_balances(currency),
        "debts":    tracker.get_debts(currency),
    })


@app.route("/api/add_user", methods=["POST"])
def api_add_user():
    name = request.json.get("name", "").strip()
    if not name:
        return jsonify({"ok": False, "msg": "Name cannot be empty."})
    ok, msg = tracker.add_user(name)
    return jsonify({"ok": ok, "msg": msg})


@app.route("/api/add_expense", methods=["POST"])
def api_add_expense():
    data         = request.json
    payer        = data.get("payer", "")
    amount       = float(data.get("amount", 0))
    participants = data.get("participants", [])
    split_ratio  = data.get("split_ratio", None)   # list of floats or null

    if not payer or amount <= 0 or not participants:
        return jsonify({"ok": False, "msg": "Missing fields."})

    ok, msg = tracker.add_expense(payer, amount, participants, split_ratio)
    return jsonify({"ok": ok, "msg": msg})


@app.route("/api/partial_payment", methods=["POST"])
def api_partial():
    data    = request.json
    debtor  = data.get("debtor", "")
    creditor= data.get("creditor", "")
    amount  = float(data.get("amount", 0))
    if not debtor or not creditor or amount <= 0:
        return jsonify({"ok": False, "msg": "Missing fields."})
    ok, msg = tracker.partial_payment(debtor, creditor, amount)
    return jsonify({"ok": ok, "msg": msg})


@app.route("/api/export")
def api_export():
    csv_data = tracker.export_csv()
    return send_file(
        io.BytesIO(csv_data.read().encode()),
        mimetype="text/csv",
        as_attachment=True,
        download_name="expenses.csv"
    )


if __name__ == "__main__":
    app.run(debug=True, port=5050)