# 🔗 Python URL Shortener

A lightweight URL shortener web app built with **Flask**. Paste any long URL and
get a short, shareable link that redirects to the original — with click tracking.

## Features

- Shortens any valid `http://` or `https://` URL into a random 6-character code
- Redirects short links to their original destination
- Tracks number of clicks per link
- Records creation date/time for each link
- Simple, styled web UI showing all shortened links in a table
- URL validation and normalization (auto-adds `https://` if missing)
- Local JSON-based storage (`url_db.json`) — no database setup needed

## Requirements

- Python 3.8+
- Flask

Install dependencies:

```bash
pip install flask
```

## Usage

```bash
python url_short.py
```

The app runs at `http://127.0.0.1:5000/` by default.

1. Open the URL above in your browser.
2. Paste a long URL into the input box and click **Shorten**.
3. Copy the generated short URL and share it — visiting it will redirect to the
   original page and increment its click count.

### Enabling debug mode (development only)

Debug mode is **off** by default for safety. To turn it on locally:

```bash
# Windows (PowerShell)
$env:FLASK_DEBUG="1"; python url_short.py

# Mac/Linux
FLASK_DEBUG=1 python url_short.py
```

⚠️ Never run with debug mode enabled in production.

## How it works

- Each submitted URL is validated and normalized, then assigned a random
  6-character short code.
- Links are stored in `url_db.json` as `{ short_code: { original_url, clicks, created } }`.
- Visiting `/<code>` looks up the code, increments its click counter, and
  redirects to the original URL.
- Legacy or malformed database entries are automatically normalized on load.

## License

Free to use and modify.
