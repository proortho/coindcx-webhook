import os, time, hmac, hashlib, json
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

API_KEY = os.getenv("COINDCX_API_KEY")
API_SECRET = os.getenv("COINDCX_API_SECRET")
WEBHOOK_TOKEN = os.getenv("WEBHOOK_TOKEN")

COINDCX_URL = "https://api.coindcx.com/exchange/v1/orders/create"

@app.route("/webhook", methods=["POST"])
def webhook():

    if request.headers.get("X-Webhook-Token") != WEBHOOK_TOKEN:
        return jsonify({"error": "Unauthorized"}), 403

    data = request.json
    if not data:
        return jsonify({"error": "No data"}), 400

    cmd = data["command"].split(",")

    side = cmd[2]
    market = cmd[3]
    quantity = float(cmd[4])

    payload = {
        "side": side.lower(),
        "order_type": "market",
        "market": market,
        "quantity": quantity,
        "timestamp": int(time.time() * 1000)
    }

    body = json.dumps(payload, separators=(",", ":"))
    signature = hmac.new(
        API_SECRET.encode(),
        body.encode(),
        hashlib.sha256
    ).hexdigest()

    headers = {
        "X-AUTH-APIKEY": API_KEY,
        "X-AUTH-SIGNATURE": signature,
        "Content-Type": "application/json"
    }

    r = requests.post(COINDCX_URL, data=body, headers=headers)
    return jsonify(r.json()), r.status_code


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
