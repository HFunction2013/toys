# flask-oj

A small online-judge website written with Flask: register/login, daily check-in with a
fortune draw (宜 / 忌 items), problem creation with uploaded testcases, C++ judging via
`g++`, submission history, an AC ranking and an admin panel. Templates carry Chinese text.

> **Do not expose this to the public internet.** It is a toy built for a trusted group
> (class / club / LAN). Submissions are compiled and executed on the host with no sandbox,
> the session key and admin password are hardcoded in the public source, and there is no
> CSRF/XSS protection or upload limit. See
> [Limitations and known vulnerabilities](#limitations-and-known-vulnerabilities) before
> running it anywhere; hardening every item there is a prerequisite, not a suggestion.

## What is inside

| File | Role |
|---|---|
| `flask_app.py` | Routes, SQLAlchemy models (`User`, `Problem`, `Submission`, `CheckIn`), check-in / fortune logic, admin actions |
| `judgecpp.py` | Compiles the submitted C++ with `g++`, runs it against one testcase with a 3 s timeout, returns `(verdict, message)` with verdict `AC` / `WA` / `CE` / `TLE` / `RE`; the verdict code is what gets stored |
| `templates/` | Jinja2 pages (`problems`, `problem_detail`, `submit`, `rank`, `checkin`, `create_problem`, `admin`, `login`, `register`) |
| `static/1678745.png` | Avatar image served at `/favicon.png` (the data is actually WebP, the name is only a convention) |
| `requirements.txt` | Direct Python dependencies (`Flask`, `Flask-SQLAlchemy`) |

## Running

```bash
pip install -r requirements.txt
g++ --version            # required by judgecpp.py
flask --app flask_app run
```

`requirements.txt` pins the two direct dependencies (`Flask`, `Flask-SQLAlchemy`; Werkzeug and
SQLAlchemy come with them) to the 3.x lines the app was tested on. `flask_app.py` has no
`app.run()` block, so start it through the `flask` CLI. On first start
it creates its SQLite database (`oj.db`, in Flask's instance folder) and the `testcases/`
folder, and adds the `check_in` table to older databases that lack it.

## First run

1. Register a normal account at `/register` and log in.
2. Open `/admin/create_master` while no admin exists — it creates `admin` with the default
   password coded in `create_master` and prints it once.
3. Create problems at `/create` (Markdown body with `$...$` math, plus any number of
   input/output testcase pairs).

## Limitations and known vulnerabilities

### Critical

- **Arbitrary code execution through the judge.** `judgecpp.py` compiles the submitted C++
  and runs the resulting binary directly as the Flask process user. There is no sandbox, no
  container, no seccomp, no `setrlimit` (memory, file size, processes, CPU), no dropped
  privileges, and no network restriction; the only limit is a 3 s wall-clock timeout, and
  grandchild processes survive it. A submission can read the source and `app.secret_key`,
  read `oj.db` (password hashes, every submission), read every problem's `testcases/`
  inputs and expected outputs, write or delete files in the workspace, and open sockets; a
  fork bomb or a huge allocation takes down the host. A public deployment needs at least a
  container/jail per run, a throwaway low-privilege user, rlimits, no network and a scratch
  filesystem.
- **Session cookie forgery / instant admin takeover.** `app.secret_key = "my-oj-secret-key"`
  is hardcoded in the public source. Anyone can sign a Flask session with `user_id`,
  `username`, `is_admin=True` and reach `/admin` without a password. Cookies also have no
  `Secure` / `HttpOnly` / `SameSite` settings and sessions never expire.
- **Unauthenticated admin creation with a published password.** `GET /admin/create_master`
  has no auth check: while no admin exists, the first visitor becomes `admin` with the
  hardcoded password `OJ-default123456` that this README (and the source) publish. The
  admin reset endpoint likewise sets passwords to the fixed `123456`.

### High

- **No CSRF protection.** Every state-changing endpoint (login, register, check-in, create
  problem, submit, admin delete/reset) lacks a token, and the destructive admin actions
  (`/admin/del_user/<id>`, `/admin/del_problem/<id>`, `/admin/reset_pwd/<id>`, `/logout`)
  are plain GET links — a single image or link opened by a logged-in admin performs them.
- **Stored XSS through problem statements.** Any logged-in user can create a problem
  (`/create`), and `problem_detail.html` / `submit.html` feed the Markdown through
  `marked.parse()` into `innerHTML` without sanitizing embedded HTML, so `<script>` /
  event-handler markup runs in every viewer's session, including an admin's.
- **Flat trust model.** Every logged-in user can create problems, and there is no ownership
  check on problems and no role split beyond the single `is_admin` flag; the admin panel
  loads every user, problem and submission (full source code) in one page, and problem
  statements are rendered as trusted HTML for all viewers.
- **No upload or compile limits.** `MAX_CONTENT_LENGTH` is unset and compilation
  deliberately has no timeout (`# 编译：去掉 timeout`), so large uploads or a pathological
  template program can fill the disk or pin the CPU; testcase files are loaded fully into
  memory for every submission.
- **Credential handling.** No password policy, no login rate limit or lockout, no email
  verification; the default admin and reset passwords are fixed weak strings.
- **Leaked child processes.** On timeout `judgecpp.py` kills only the direct child; any
  grandchild the submission spawned keeps running.
- **Deployment defaults.** Only the Flask development server is documented (no WSGI server,
  no HTTPS/secure cookie config, no logging, no error pages); the judge runs as whatever
  user started Flask. Intended to run on `127.0.0.1` only, behind your own proxy if at all.

### Functional bugs and missing pieces

- **Check-in streak never grows.** `ci.last_checkin_date` is overwritten with today before
  it is compared with yesterday, so the comparison is always false and
  `continuous_days` resets to 1.
- **Silent database upgrade failure.** `upgrade_database()` calls `db.inspect(db.engine)`
  (not provided by Flask-SQLAlchemy) inside a bare `try/except: pass`, so the legacy
  `check_in` table creation never runs and real errors are swallowed.
- **Legacy `Model.query` API.** The app still uses the legacy Flask-SQLAlchemy query API
  throughout (`User.query.get`, `Problem.query.get_or_404`, …); it works on SQLAlchemy 2.x
  but is deprecated in favour of `db.session.get` / `db.session.execute(select(...))`.
- **Broken favicon.** The route serves `static/favicon.png` but the shipped file is
  `static/1678745.png` (WebP), so `/favicon.png` returns 404.
- **No tests.** No automated tests; `templates/index.html` is empty and unused; pages have
  no pagination.
- **No cleanup on delete.** Deleting a problem leaves its `testcases/p_*` folder behind;
  deleting a user leaves their submissions behind.
