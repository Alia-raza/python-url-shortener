from flask import Flask, redirect, request, render_template_string
from urllib.parse import urlparse
import random
import string
import json
import os
from datetime import datetime

app = Flask(__name__)
DB_FILE = "url_db.json"


def normalize_db_entry(entry):
    if isinstance(entry, dict):
        original_url = entry.get("original_url") or entry.get("url") or entry.get("target") or ""
        clicks = entry.get("clicks", 0)
        created = entry.get("created") or datetime.now().strftime("%Y-%m-%d %H:%M")
        return {
            "original_url": original_url if isinstance(original_url, str) else str(original_url),
            "clicks": int(clicks) if isinstance(clicks, int) else 0,
            "created": created if isinstance(created, str) else datetime.now().strftime("%Y-%m-%d %H:%M"),
        }

    if isinstance(entry, str):
        return {
            "original_url": entry,
            "clicks": 0,
            "created": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }

    return {
        "original_url": "",
        "clicks": 0,
        "created": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }


def load_db():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r") as f:
            raw_db = json.load(f)

        if not isinstance(raw_db, dict):
            return {}

        normalized_db = {}
        changed = False
        for code, entry in raw_db.items():
            normalized_entry = normalize_db_entry(entry)
            normalized_db[code] = normalized_entry
            if normalized_entry != entry:
                changed = True

        if changed:
            save_db(normalized_db)
        return normalized_db

    return {}


def save_db(db):
    with open(DB_FILE, "w") as f:
        json.dump(db, f, indent=2)


def generate_short_code(length=6):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))


def normalize_url(url):
    url = url.strip()
    if not url:
        raise ValueError("URL cannot be empty")

    parsed = urlparse(url)
    if parsed.scheme in {"http", "https"} and parsed.netloc:
        return url

    if parsed.scheme and parsed.scheme not in {"http", "https"}:
        raise ValueError("Only http:// or https:// URLs are supported")

    if "://" in url:
        raise ValueError("Invalid URL format")

    return f"https://{url}"


def is_valid_redirect_target(url):
    parsed = urlparse(url)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


PAGE = """
<!DOCTYPE html>
<html>
<head>
<title>URL Shortener</title>
<style>
    * { box-sizing: border-box; }
    body {
        font-family: 'Segoe UI', Arial, sans-serif;
        background: linear-gradient(135deg, #6a11cb 0%, #2575fc 100%);
        min-height: 100vh;
        margin: 0;
        padding: 40px 20px;
        display: flex;
        justify-content: center;
    }
    .card {
        background: white;
        border-radius: 16px;
        padding: 32px;
        max-width: 600px;
        width: 100%;
        box-shadow: 0 20px 40px rgba(0,0,0,0.2);
    }
    h1 {
        margin-top: 0;
        color: #2575fc;
        text-align: center;
    }
    form {
        display: flex;
        gap: 8px;
        margin-bottom: 20px;
    }
    input[type=text] {
        flex: 1;
        padding: 12px 14px;
        border: 2px solid #eee;
        border-radius: 8px;
        font-size: 15px;
        outline: none;
    }
    input[type=text]:focus {
        border-color: #2575fc;
    }
    button {
        background: #2575fc;
        color: white;
        border: none;
        padding: 12px 20px;
        border-radius: 8px;
        font-size: 15px;
        cursor: pointer;
    }
    button:hover { background: #1a5fd4; }
    .result {
        background: #eaf3ff;
        border-radius: 8px;
        padding: 14px;
        margin-bottom: 20px;
        word-break: break-all;
    }
    .error {
        background: #ffeaea;
        color: #c0392b;
        border-radius: 8px;
        padding: 14px;
        margin-bottom: 20px;
    }
    table {
        width: 100%;
        border-collapse: collapse;
        font-size: 14px;
    }
    th, td {
        text-align: left;
        padding: 8px;
        border-bottom: 1px solid #eee;
    }
    th { color: #888; font-weight: 600; }
    a { color: #2575fc; text-decoration: none; }
    .badge {
        background: #eee;
        border-radius: 20px;
        padding: 2px 10px;
        font-size: 12px;
        color: #555;
    }
</style>
</head>
<body>
<div class="card">
    <h1>🔗 URL Shortener</h1>
    <form method="POST">
        <input type="text" name="url" placeholder="Paste a long URL here..." required>
        <button type="submit">Shorten</button>
    </form>

    {% if short_url %}
    <div class="result">
        ✅ Short URL: <a href="{{ short_url }}" target="_blank">{{ short_url }}</a>
    </div>
    {% endif %}

    {% if error %}
    <div class="error">⚠️ {{ error }}</div>
    {% endif %}

    {% if links %}
    <table>
        <tr><th>Short Code</th><th>Original URL</th><th>Clicks</th><th>Created</th></tr>
        {% for code, info in links.items() %}
        <tr>
            <td><a href="/{{ code }}">/{{ code }}</a></td>
            <td>{{ info.original_url[:40] }}{% if info.original_url|length > 40 %}...{% endif %}</td>
            <td><span class="badge">{{ info.clicks }}</span></td>
            <td>{{ info.created }}</td>
        </tr>
        {% endfor %}
    </table>
    {% endif %}
</div>
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def home():
    short_url = None
    error = None
    db = load_db()

    if request.method == "POST":
        try:
            original_url = normalize_url(request.form["url"])
        except ValueError as exc:
            error = str(exc)
        else:
            while True:
                code = generate_short_code()
                if code not in db:
                    break
            db[code] = {
                "original_url": original_url,
                "clicks": 0,
                "created": datetime.now().strftime("%Y-%m-%d %H:%M")
            }
            save_db(db)
            short_url = request.host_url + code

    sorted_links = dict(sorted(db.items(), key=lambda x: x[1].get("created", ""), reverse=True))
    return render_template_string(PAGE, short_url=short_url, error=error, links=sorted_links)


@app.route("/<code>")
def redirect_to_url(code):
    db = load_db()
    entry = db.get(code)

    if not entry:
        return "URL not found!", 404

    original_url = entry.get("original_url", "")
    if not is_valid_redirect_target(original_url):
        return "Invalid redirect URL", 400

    entry["clicks"] += 1
    save_db(db)
    return redirect(original_url)


if __name__ == "__main__":
    # Debug mode is OFF by default for safety.
    # To enable it locally for development, run:
    #   Windows (PowerShell): $env:FLASK_DEBUG="1"; py url_short.py
    #   Mac/Linux: FLASK_DEBUG=1 python url_short.py
    debug_mode = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(debug=debug_mode)