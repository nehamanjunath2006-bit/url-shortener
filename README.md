# Shortify — URL Shortener
An upgrade of the original FastAPI URL shortener by nehamanjunath2006-bit. It retains the original Base62 alphabet and route/service organization and adds a frontend, SQLite persistence, redirects, click counts, and local-browser history.

## Windows quick start
1. Back up your existing folder first. Extract the ZIP **into** your cloned project folder, replacing the files with the same names when prompted. Do not delete your .git folder.
2. Install Python 3.10+ if you haven't already.
3. Double-click START_SHORTIFY.bat, or run the following commands in PowerShell from the project directory:

    py -3 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe -m uvicorn app:app --reload

4. Open http://127.0.0.1:8000/ in a browser.
5. Paste an HTTP or HTTPS URL, shorten, copy or open the short link. Refresh My links to see recorded clicks.
6. Stop with Ctrl+C in the terminal. Start again with the last command.

Swagger API: http://127.0.0.1:8000/docs

## Database and design
The database is created automatically as url_shortener.db. SQLite is accessed via Python's standard library instead of SQLAlchemy, avoiding extra dependencies and inconsistent PostgreSQL connection code. The original in-memory cache is bounded and expiring; the rate limiter is connected to the POST endpoint and allows 100 creations/minute per client (per process). Analytics stores only code and click timestamp, not IP or user agent. History remembers the last 100 codes in this browser; the database still holds all created links.

If you have an older local database, make a backup before running; this version expects urls(id, long_url, short_code, created_at) and analytics(id, short_code, clicked_at). Set URL_SHORTENER_DB to an alternate path to start fresh. Do not delete existing data.

## Tests
Install development dependencies:
    .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
    .\.venv\Scripts\python.exe -m unittest discover -s tests -v

## Going public
Localhost links work only on the computer hosting the application. For sharing with others, deploy the FastAPI app to a server with HTTPS, set PUBLIC_BASE_URL to your public origin, and use a durable volume for URL_SHORTENER_DB. This is a local demo, not a production-ready public service: add appropriate abuse controls, monitoring, authentication for private analytics, and a shared rate limiter/cache when using multiple processes. Short links are sequential and not secret. Avoid shortening private URLs. No credentials are required locally; rotate any real password previously committed to Git.
