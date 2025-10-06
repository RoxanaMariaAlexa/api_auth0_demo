import os
import json
import requests

from urllib.parse import quote_plus, urlencode
from flask import Flask, render_template, redirect, url_for, session, request, abort
from authlib.integrations.flask_client import OAuth
from dotenv import load_dotenv, find_dotenv

env_path = find_dotenv()
if env_path:
    load_dotenv(env_path)

AUTH0_DOMAIN       = os.getenv("AUTH0_DOMAIN")
AUTH0_CLIENT_ID    = os.getenv("AUTH0_CLIENT_ID")
AUTH0_CLIENT_SECRET= os.getenv("AUTH0_CLIENT_SECRET")
AUTH0_AUDIENCE     = os.getenv("AUTH0_AUDIENCE")
APP_SECRET_KEY     = os.getenv("APP_SECRET_KEY", "dev")
API_BASE           = os.getenv("API_BASE", "http://127.0.0.1:8000")
PORT               = int(os.getenv("PORT", "5000"))

app = Flask(__name__)
app.secret_key = APP_SECRET_KEY

oauth = OAuth(app)
oauth.register(
    "auth0",
    client_id=AUTH0_CLIENT_ID,
    client_secret=AUTH0_CLIENT_SECRET,
    client_kwargs={
        "scope": "openid profile email",
    },
    server_metadata_url=f"https://{AUTH0_DOMAIN}/.well-known/openid-configuration",
)

def require_login():
    if "access_token" not in session:
        return False
    return True

@app.route("/")
def home():
    return redirect(url_for("receipts"))

@app.route("/login")
def login():
    return oauth.auth0.authorize_redirect(
        redirect_uri=url_for("callback", _external=True),
        audience=AUTH0_AUDIENCE,
    )

@app.route("/callback")
def callback():
    token = oauth.auth0.authorize_access_token()
    session["access_token"] = token.get("access_token")
    session["id_token"] = token.get("id_token")
    session["user"] = token
    return redirect(url_for("receipts"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(
        "https://" + AUTH0_DOMAIN
        + "/v2/logout?"
        + urlencode(
            {
                "returnTo": url_for("home", _external=True),
                "client_id": AUTH0_CLIENT_ID,
            },
            quote_via=quote_plus,
        )
    )

@app.route("/receipts")
def receipts():
    if not require_login():
        return redirect(url_for("login"))

    access_token = session.get("access_token")
    if not access_token:
        return redirect(url_for("login"))


    user_id = request.args.get("user_id", type=int) or 1

    url = f"{API_BASE}/api/receipts"
    try:
        resp = requests.get(
            url,
            params={"user_id": user_id},
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=8,
        )
    except Exception as e:
        return f"Upstream API error: {e}", 502

    if not resp.ok:
        return f"Upstream API error: {resp.status_code} {resp.text}", 502

    data = resp.json()
    return render_template("receipts.html", receipts=data, user_id=user_id)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)