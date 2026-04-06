# Settle. — Cash Flow Minimizer

> Track group expenses and settle debts in the minimum possible number of transactions.

Built with Python (Flask) on the backend — the `User` and `ExpenseTracker` classes are the core logic, wrapped with a lightweight web interface. No database, no login, no framework overhead.

---

## Features

- Add members and record shared expenses
- Equal split or custom ratio split
- Partial payments — record how much has been paid so far
- Multi-currency view — INR, USD, EUR
- Export all expenses to CSV
- Runs fully in-memory (restart = fresh state)

---

## How to run

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/settle-cashflow-minimizer.git
cd settle-cashflow-minimizer

# 2. Install Flask
pip install flask

# 3. Run
python app.py
```

Open `http://localhost:5050` in your browser.

---

## Project structure

```
settle-cashflow-minimizer/
├── app.py              ← Python backend (your original logic + Flask routes)
└── templates/
    └── index.html      ← Single-page frontend (HTML/CSS/JS, no framework)
```


## API endpoints

| Method | Route | What it does |
|--------|-------|--------------|
| GET | `/` | Serves the frontend |
| GET | `/api/state?currency=INR` | Returns users, expenses, balances, debts |
| POST | `/api/add_user` | Adds a new member |
| POST | `/api/add_expense` | Records an expense |
| POST | `/api/partial_payment` | Records a partial payment |
| GET | `/api/export` | Downloads expenses.csv |



## Tech

- **Backend** — Python 3, Flask
- **Frontend** — HTML, CSS, vanilla JavaScript
- **Storage** — in-memory (Python dicts)
- **Fonts** — Fraunces, IBM Plex Mono, IBM Plex Sans
