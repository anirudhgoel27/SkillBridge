# SkillBridge

**Individual portfolio edition by [Anirudh Goel](https://github.com/anirudhgoel27)**

SkillBridge helps students find internships, research opportunities and academic projects based on their skills. Faculty can publish openings, review applications and identify skill gaps.

## Career Lab

Students can compare opportunities, review a résumé, explore public GitHub projects, ask questions about open roles and practise a three-question interview. The matching score combines weighted skill fit (70%) and profile similarity (30%) when a role lists requirements.

See [Career Lab setup](CAREER_LAB.md) for local AI configuration and fallback behaviour.

## Local development on Windows

Requires Python 3.14, Node.js 24 and npm. From PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm.cmd ci
npm.cmd run build:css
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
```

Open http://127.0.0.1:8000/. The `runserver` command defaults to `config.settings_dev`, which enables Django's local static file server; an explicitly set `DJANGO_SETTINGS_MODULE` or `DJANGO_DEBUG=false` takes precedence. WSGI, ASGI and other management commands default to `config.settings`, where debug is disabled. Use `npm.cmd run watch:css` during frontend development. SQLite is the default; set `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST` and `POSTGRES_PORT` for PostgreSQL. Supply a strong `DJANGO_SECRET_KEY` and appropriate `DJANGO_ALLOWED_HOSTS` outside local development. Production deployment and PostgreSQL have not yet been verified.

For fictional local demo accounts, set `$env:SKILLBRIDGE_ALLOW_DEMO_SEED='1'` and `$env:SKILLBRIDGE_DEMO_PASSWORD` to a local password of at least 12 characters, then run `.\.venv\Scripts\python.exe manage.py seed_demo`. The command prints that password and resets only the expected demo accounts' passwords to it. Reusing the same password makes repeated runs idempotent. It refuses PostgreSQL and is intended only for an explicitly authorised local environment. Never use demo credentials on a public instance.

Expired published opportunities close automatically when the opportunity list or faculty dashboard is visited. Run `.\.venv\Scripts\python.exe manage.py close_expired_opportunities` separately to close them without a visit; schedule this command using Windows Task Scheduler or cron with the project directory and environment configured. Deadlines remain open through the configured local date.

Run `.\.venv\Scripts\python.exe -m pytest -v`, `.\.venv\Scripts\ruff.exe check .`, `.\.venv\Scripts\ruff.exe format --check .`, and `.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run` to verify changes.


## Design system

The interface uses midnight navy navigation, indigo and violet hero surfaces, pearl backgrounds, and category-specific accents. Inter and Plus Jakarta Sans are served locally with system fallbacks. Shared component and motion guidance is in `docs/DESIGN_SYSTEM.md`; Tailwind compiles the source layers into `static/css/app.css`.

## Private resumes and application notes

Students can manage a PDF resume in My Profile and optionally attach a separate snapshot and a plain-text note when applying. PDF uploads are limited to 5 MB and checked on the server. Students can download their own files; the opportunity owner can download an application snapshot only while the opportunity is visible and the application is not withdrawn. Replacing a profile resume does not alter submitted snapshots.

Set `PRIVATE_MEDIA_ROOT` to a private directory outside the public static files. The default is `private_media/` in the project directory, ignored by Git. Deployments must provision persistent private storage, back it up securely and restrict filesystem access. Production storage and deployment configuration have not been verified.
