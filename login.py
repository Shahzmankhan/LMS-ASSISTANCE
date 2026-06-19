# login.py
"""Login helper using requests (no Selenium).

This is more stable for scraping Moodle pages and avoids browser driver issues.
"""

import requests
from bs4 import BeautifulSoup
import config


def login():
    """Return an authenticated requests.Session for the LMS."""
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    })

    print("Fetching login page...")
    resp = session.get(config.LMS_URL, timeout=15)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    login_form = soup.find("form", id="login")
    if not login_form:
        raise RuntimeError("Could not find LMS login form; site layout may have changed.")

    payload = {}
    for inp in login_form.find_all("input"):
        name = inp.get("name")
        if not name:
            continue
        payload[name] = inp.get("value", "")

    payload["username"] = config.USERNAME
    payload["password"] = config.PASSWORD

    post_url = login_form.get("action") or config.LMS_URL
    post_url = requests.compat.urljoin(config.LMS_URL, post_url)

    print("Submitting login form...")
    resp = session.post(post_url, data=payload, timeout=15)
    resp.raise_for_status()

    # If we still land on a login page (or the form is present), login likely failed.
    if "login/index.php" in resp.url or "<form" in resp.text.lower() and "id=\"login\"" in resp.text.lower():
        snippet = resp.text[:200].replace('\n', ' ')
        raise RuntimeError(f"Login appears to have failed; check credentials. Response URL: {resp.url} ; snippet: {snippet}")

    print("[OK] Login successful")
    return session
