# flask-oj

A small online-judge website written with Flask: register/login, daily check-in with a
fortune draw (宜 / 忌 items), problem creation with uploaded testcases, C++ judging via
`g++`, submission history, an AC ranking and an admin panel. Templates carry Chinese text.

## What is inside

| File | Role |
|---|---|
| `flask_app.py` | Routes, SQLAlchemy models (`User`, `Problem`, `Submission`, `CheckIn`), check-in / fortune logic, admin actions |
| `judgecpp.py` | Compiles the submitted C++ with `g++`, runs it against each testcase with a 3 s timeout, returns `AC` / `WA` / `CE` / `TLE` |
| `templates/` | Jinja2 pages (`problems`, `problem_detail`, `submit`, `rank`, `checkin`, `create_problem`, `admin`, `login`, `register`) |
| `static/1678745.png` | Avatar image served at `/favicon.png` (the data is actually WebP, the name is only a convention) |

## Running

```bash
pip install flask flask-sqlalchemy
g++ --version            # required by judgecpp.py
flask --app flask_app run
```

`flask_app.py` has no `app.run()` block, so start it through the `flask` CLI. On first start
it creates its SQLite database (`oj.db`, in Flask's instance folder) and the `testcases/`
folder, and adds the `check_in` table to older databases that lack it.

## First run

1. Register a normal account at `/register` and log in.
2. Open `/admin/create_master` while no admin exists — it creates `admin` with the default
   password coded in `create_master` and prints it once.
3. Create problems at `/create` (Markdown body with `$...$` math, plus any number of
   input/output testcase pairs).

## Notes

- The judge runs compiled binaries directly with no sandbox — fine for a school / club toy
  behind a login, not for untrusted public traffic.
- `app.secret_key` and the default admin / reset passwords are hardcoded placeholder strings
  in `flask_app.py`; change them before exposing the app to the internet.
- The ranking query looks for the result string `AC 通过` while `submit` stores `AC`; counts
  may read zero unless the two spellings are reconciled.
