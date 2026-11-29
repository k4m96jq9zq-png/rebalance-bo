
from flask import Flask, request, jsonify
from datetime import datetime, timezone
import json
import os

app = Flask(__name__)

LOG_FILE = "signals.jsonl"

@app.route("/", methods=["GET"])
def home():
    return "Rebalance Bot Receiver is running", 200

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"status": "error", "message": "Invalid JSON"}), 400

    required = ["event", "direction", "step", "price", "symbol", "timeframe"]

    if any(key not in data for key in required):
        return jsonify({"status": "error", "message": "Missing fields"}), 400

    if data["event"] != "rebalance":
        return jsonify({"status": "ignored"}), 200

    if data["direction"] not in ["up", "down"]:
        return jsonify({"status": "error", "message": "Invalid direction"}), 400

    record = {
        "received_at": datetime.now(timezone.utc).isoformat(),
        "signal": data
    }

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

    print("SIGNAL RECEIVED:", record)

    return jsonify({"status": "received", "signal": data}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
@app.route("/test", methods=["GET"])
def test():
    return jsonify({
        "status": "ok",
        "message": "Test endpoint is working"
    }), 200
