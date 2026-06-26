# FitZone Gym Management System

A desktop Gym Management System built with **Python**, **Tkinter** (GUI), and **SQLite** (database).

## Features
- 🔐 Admin login (password hashed with SHA-256, never stored in plain text)
- 👥 Member management — add, edit, delete, search, auto-calculated plan expiry
- 🔁 Membership renewal (extends from current expiry date)
- 📋 Daily attendance check-in by Member ID (prevents duplicate same-day check-ins)
- 💳 Payment recording + full payment history with search
- 📊 Reports — monthly revenue bar chart & active/expired pie chart
- 🏠 Live dashboard — active members, today's revenue, today's check-ins, members expiring within 7 days

## Requirements
- Python 3.8+
- Tkinter (bundled with most Python installs — on Linux you may need `sudo apt install python3-tk`)
- (Optional, for the Reports charts) `matplotlib`

## Setup

```bash
# 1. (Optional but recommended) create a virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 2. Install the optional dependency for charts
pip install -r requirements.txt

# 3. Run the app
python main.py
```

The SQLite database file (`gym.db`) is created automatically the first time you run the app —
no manual database setup required.

## Default Login
```
Username: admin
Password: admin123
```
**Change this immediately for real use** — currently there's no in-app "change password"
screen, so you can update it directly via Python:

```python
import database
database.init_db()
conn = database.get_connection()
conn.execute(
    "UPDATE admins SET password_hash = ? WHERE username = 'admin'",
    (database.hash_password("your_new_password"),)
)
conn.commit()
conn.close()
```

## Project Structure
```
gym_management/
├── main.py                 # Entry point — run this
├── config.py                # Colors, fonts, plans, constants
├── database.py               # All SQLite queries (data access layer)
├── utils.py                  # Validation helpers + reusable styled widgets
├── requirements.txt
└── gui/
    ├── login_window.py
    ├── dashboard.py           # Sidebar + frame switching
    ├── home_frame.py          # Dashboard overview / stat cards
    ├── members_frame.py       # Member CRUD
    ├── attendance_frame.py    # Daily check-in
    ├── payments_frame.py      # Payment recording + history
    └── reports_frame.py       # Charts
```

## Customizing Membership Plans / Prices
Edit `MEMBERSHIP_PLANS` in `config.py`:
```python
MEMBERSHIP_PLANS = {
    "Monthly": (3000, 30),       # (price in PKR, duration in days)
    "Quarterly": (8000, 90),
    "Half-Yearly": (15000, 180),
    "Yearly": (28000, 365),
}
```

## Notes
- Built entirely with the Python standard library (`tkinter`, `sqlite3`, `hashlib`) — only
  the Reports screen needs the optional `matplotlib` package.
- The database file lives next to the script, so it works no matter which folder you run
  `python main.py` from.
