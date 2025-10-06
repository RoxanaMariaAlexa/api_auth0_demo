import os, json
from urllib.request import urlopen

from flask import Flask, jsonify, request, abort
from flask_cors import CORS
from dotenv import find_dotenv, load_dotenv
from jose import jwt

env_path = find_dotenv()
load_dotenv(env_path)

#print("AUTH_DOMAIN = ", repr(os.getenv("AUTH0_DOMAIN")))
#print("AUTH_AUDIENCE = ", repr(os.getenv("AUTH0_AUDIENCE")))

AUTH0_DOMAIN   = os.getenv("AUTH0_DOMAIN")           
AUTH0_AUDIENCE = os.getenv("AUTH0_AUDIENCE")          
APP_SECRET_KEY = os.getenv("APP_SECRET_KEY", "dev")
ALGORITHMS     = ["RS256"]

app = Flask(__name__)
app.secret_key = APP_SECRET_KEY

allowed_origin = os.getenv("API_ALLOWED_ORIGIN", "http://127.0.0.1:3000")
CORS(app, resources={r"/*": {"origins": [allowed_origin, "http://localhost:3000"]}})

receipts = [
    {
        "id": 1,
        "user_id": 10059250444938975266,
        "store": "Profi Rom Food SRL",
        "address": "Str. Nationala, nr. 33-35, Iasi",
        "items": [
            {"name": "Avias Bas Seas", "qty": 1, "price": 14.35, "discount": 1.9},
            {"name": "Banane", "qty": 0.253, "price": 6.99},
            {"name": "Kinder Happy Hippo", "qty": 1, "price": 3.65},
            {"name": "Franzela alba feliata", "qty": 1, "price": 2.75}
        ],
        "subtotal": 19.26,
        "tva": {"A": 21.00, "B": 11.00},
        "total_tva": 5.54,
        "total": 19.26,
        "payment_method": "CASH",
        "cash_given": 25.00,
        "cash_returned": 5.74,
        "date": "2025-10-05"
    },
    {
        "id": 2,
        "user_id": 1,
        "store": "Lidl SRL",
        "address": "Sos. Nicolina, nr. 80, Iasi",
        "items": [
            {"name": "Lapte 3.5%", "qty": 2, "price": 6.50},
            {"name": "Oua 10 buc", "qty": 1, "price": 9.00},
            {"name": "Paine neagra", "qty": 1, "price": 4.50}
        ],
        "subtotal": 26.50,
        "tva": {"A": 19.00, "B": 9.00},
        "total_tva": 4.75,
        "total": 26.50,
        "payment_method": "CARD",
        "cash_given": 0,
        "cash_returned": 0,
        "date": "2025-10-04"
    },
    {
        "id": 3,
        "user_id": 2,
        "store": "Kaufland Romania",
        "address": "Bd. Socola, nr. 7, Iasi",
        "items": [
            {"name": "Apa plată Dorna 2L", "qty": 6, "price": 2.20},
            {"name": "Mere Golden", "qty": 1.2, "price": 5.80},
            {"name": "Branza telemea", "qty": 0.5, "price": 22.50}
        ],
        "subtotal": 40.10,
        "tva": {"A": 19.00},
        "total_tva": 7.62,
        "total": 40.10,
        "payment_method": "CARD",
        "cash_given": 0,
        "cash_returned": 0,
        "date": "2025-10-02"
    },
    {
        "id": 4,
        "user_id": 3,
        "store": "Mega Image SRL",
        "address": "Str. Pacurari 180, Iasi",
        "items": [
            {"name": "Cafea Jacobs 250g", "qty": 1, "price": 14.99},
            {"name": "Zahăr 1kg", "qty": 1, "price": 5.20},
            {"name": "Lapte Zuzu 1L", "qty": 2, "price": 6.90}
        ],
        "subtotal": 34.99,
        "tva": {"A": 19.00},
        "total_tva": 6.65,
        "total": 34.99,
        "payment_method": "CASH",
        "cash_given": 50.00,
        "cash_returned": 15.01,
        "date": "2025-10-01"
    },
    {
        "id": 5,
        "user_id": 2,
        "store": "Profi Rom Food SRL",
        "address": "Str. Tatarași Nord, nr. 12, Iasi",
        "items": [
            {"name": "Coca-Cola 2L", "qty": 1, "price": 8.50},
            {"name": "Chips Lay's 140g", "qty": 1, "price": 7.20},
            {"name": "Apa minerala Borsec 1.5L", "qty": 2, "price": 3.10}
        ],
        "subtotal": 21.90,
        "tva": {"A": 19.00},
        "total_tva": 4.16,
        "total": 21.90,
        "payment_method": "CARD",
        "cash_given": 0,
        "cash_returned": 0,
        "date": "2025-09-29"
    },
    {
        "id": 6,
        "user_id": 3,
        "store": "Lidl SRL",
        "address": "Str. Moara de Foc, Iasi",
        "items": [
            {"name": "Spaghete Barilla 500g", "qty": 2, "price": 7.50},
            {"name": "Ulei Floarea Soarelui 1L", "qty": 1, "price": 10.20},
            {"name": "Pulpa de pui", "qty": 1.3, "price": 14.80}
        ],
        "subtotal": 42.30,
        "tva": {"A": 19.00},
        "total_tva": 8.03,
        "total": 42.30,
        "payment_method": "CASH",
        "cash_given": 50.00,
        "cash_returned": 7.70,
        "date": "2025-09-28"
    },
    {
        "id": 7,
        "user_id": 1,
        "store": "Carrefour SA",
        "address": "Iulius Mall, Iasi",
        "items": [
            {"name": "Sampon Head&Shoulders", "qty": 1, "price": 21.99},
            {"name": "Pasta de dinti Colgate", "qty": 1, "price": 10.50},
            {"name": "Gel de dus Nivea", "qty": 1, "price": 17.40}
        ],
        "subtotal": 49.89,
        "tva": {"A": 19.00},
        "total_tva": 9.47,
        "total": 49.89,
        "payment_method": "CARD",
        "cash_given": 0,
        "cash_returned": 0,
        "date": "2025-09-25"
    },
    {
        "id": 8,
        "user_id": 10059250444938975266,
        "store": "Kaufland Romania",
        "address": "Str. Dacia nr. 56, Iasi",
        "items": [
            {"name": "Orez 1kg", "qty": 1, "price": 7.30},
            {"name": "Faină 1kg", "qty": 1, "price": 5.20},
            {"name": "Ulei 1L", "qty": 1, "price": 9.00}
        ],
        "subtotal": 21.50,
        "tva": {"A": 19.00},
        "total_tva": 4.08,
        "total": 21.50,
        "payment_method": "CASH",
        "cash_given": 25.00,
        "cash_returned": 3.50,
        "date": "2025-09-20"
    },
    {
        "id": 9,
        "user_id": 3,
        "store": "Mega Image SRL",
        "address": "Str. Nicolina nr. 9, Iasi",
        "items": [
            {"name": "Apa plată Aqua Carpatica 2L", "qty": 3, "price": 2.80},
            {"name": "Paine alba", "qty": 1, "price": 3.20},
            {"name": "Iaurt natural 400g", "qty": 2, "price": 2.50}
        ],
        "subtotal": 16.60,
        "tva": {"A": 19.00},
        "total_tva": 3.15,
        "total": 16.60,
        "payment_method": "CASH",
        "cash_given": 20.00,
        "cash_returned": 3.40,
        "date": "2025-09-15"
    },
    {
        "id": 10,
        "user_id": 1,
        "store": "Profi Rom Food SRL",
        "address": "Str. Vasile Lupu nr. 88, Iasi",
        "items": [
            {"name": "Bere Ursus 0.5L", "qty": 4, "price": 4.90},
            {"name": "Cipsuri Lay’s", "qty": 2, "price": 7.50},
            {"name": "Alune prajite 200g", "qty": 1, "price": 8.99}
        ],
        "subtotal": 43.29,
        "tva": {"A": 19.00},
        "total_tva": 8.23,
        "total": 43.29,
        "payment_method": "CARD",
        "cash_given": 0,
        "cash_returned": 0,
        "date": "2025-09-10"
    }
]

with urlopen(f"https://{AUTH0_DOMAIN}/.well-known/jwks.json") as f:
    JWKS = json.loads(f.read())

def verify_access_token(auth_header: str):
    if not auth_header or not auth_header.lower().startswith("bearer "):
        abort(401, description="Missing or invalid Authorization header")

    token = auth_header.split(" ", 1)[1].strip()

    try:
        header = jwt.get_unverified_header(token)
    except Exception:
        abort(401, description="Invalid token header")

    kid = header.get("kid")
    key = next((k for k in JWKS["keys"] if k.get("kid") == kid), None)
    if not key:
        abort(401, description="Public key not found")

    try:
        claims = jwt.decode(
            token=token,
            key={"kty": key["kty"], "kid": key["kid"], "use": key["use"], "n": key["n"], "e": key["e"]},
            algorithms=ALGORITHMS,
            audience=AUTH0_AUDIENCE,
            issuer=f"https://{AUTH0_DOMAIN}/",
        )
        return claims
    except Exception as e:
        abort(401, description=f"Invalid token: {e}")


@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/api/receipts")
def get_receipts():
    claims = verify_access_token(request.headers.get("Authorization"))
    sub = claims.get("sub").strip("auth0|").strip("google-oauth2|")
    print(sub)

    # user_id_q = request.args.get("user_id", type=int)
    # if user_id_q:
    #     user_id = user_id_q
    # else:
    #     user_id = 1

    # for r in receipts:
    #     print(r["user_id"])
    #     print(sub)
    #     print()
    #     if r["user_id"] == sub:
    #         print(1)
    return jsonify([r for r in receipts if str(r["user_id"]) == sub])

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8000")))