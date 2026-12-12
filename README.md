# FoodShare Simple

A beginner-friendly food donation desktop application built with Python, Tkinter and SQLite. The project is split into three separate layers: the database, the backend and the GUI. The code uses plain functions (no classes) and a green-and-cream dashboard design.

## Run the project

1. Extract the ZIP file.
2. Open the `FoodShare_Simple` folder in VS Code.
3. Run `python main.py` in the terminal.

No extra Python packages are required. The SQLite database is created automatically in `database/foodshare.db`.

## The three layers

| Layer | Folder | Job |
| --- | --- | --- |
| Database | `database/database.py` | Only talks to SQLite: connect, cursor, execute, commit, close. One plain function per query. No rules, no decisions, no messages. |
| Backend | `backend/backend.py` | Holds every rule and every message: positive quantity, no past expiry date, password length, unique email, admin cannot be registered or deleted, cannot reserve more than is available, only the owner edits his own food, approve/reject. Calls the database functions and never runs SQL. |
| GUI | `forms/` | Only reads the widgets, calls the backend, and shows what the backend returns. No SQL and no rules inside a form file. |

How one action travels through the layers (adding a donation):

1. `forms/mainform.py` reads the three text boxes and calls `backend.addDonation(...)`.
2. `backend/backend.py` checks the rules: all fields filled, quantity is a positive number, the date is a real date and not in the past. If a rule fails it returns `(False, message, 'error')` and the screen shows that message.
3. When every rule passes it calls `database.insertFood(...)`.
4. `database/database.py` opens the connection, runs the `INSERT`, commits and closes.

Every backend action returns three things: `ok`, `message` and `level` (`info`, `warning`, `error` or `none`). The form only decides which message box to use; the words come from the backend.

## Default admin account

- Email: `admin@foodshare.com`
- Password: `admin123`

The Admin account is created automatically. Admin accounts cannot be created from the public Sign Up screen. Change the default password in the database before using the application with real data.

## Account types

- **Provider:** Create food donations, view their status, update or delete their own donations, and export a CSV report. New or edited donations are marked Pending until an admin reviews them.
- **Beneficiary:** View approved and unexpired donations, reserve available quantities, and view previous reservations.
- **Admin:** View platform statistics, all users, providers, beneficiaries, donations and reservations; approve or reject donations; delete donations; and delete user accounts.

## Project structure

```text
FoodShare_Simple/
|-- main.py                 # starts the app: prepares the database, opens the login screen
|-- README.md
|-- database/
|   |-- database.py         # DATABASE LAYER: every SQLite query, nothing else
|   `-- foodshare.db        # created automatically
|-- backend/
|   `-- backend.py          # BACKEND LAYER: every rule and every message
`-- forms/                  # GUI LAYER: screens only
    |-- loginform.py        # Login screen
    |-- SignUpform.py       # Registration screen
    |-- mainform.py         # Provider and Beneficiary screens
    `-- adminform.py        # Admin dashboard
```

`main.py` adds the three folders to the import path, so each file uses a simple import:

- `import database` inside the backend.
- `import backend` inside the forms.
- `import loginform` inside `main.py`.

The code uses regular functions, Tkinter widgets, SQLite and Treeview tables. The Admin is a fixed account and is not selectable during registration.
