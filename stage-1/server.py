"""Stage-1 Flask API: in-memory exposure tracking service."""
import time
import uuid

from flask import Flask, jsonify, request

app = Flask(__name__)

# In-memory storage
EXPOSURES = {}  # id -> exposure record
USERS = {}  # user_id -> user record


def _now():
    return time.time()


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.post("/users")
def create_user():
    data = request.get_json(silent=True) or {}
    name = data.get("name")
    if not name:
        return jsonify({"error": "name is required"}), 400
    user_id = str(uuid.uuid4())
    USERS[user_id] = {"id": user_id, "name": name, "created_at": _now()}
    return jsonify(USERS[user_id]), 201


@app.get("/users/<user_id>")
def get_user(user_id):
    user = USERS.get(user_id)
    if not user:
        return jsonify({"error": "user not found"}), 404
    return jsonify(user)


@app.post("/exposures")def create_exposure():
    data = request.get_json(silent=True) or {}
    user_id = data.get("user_id")
    if not user_id or user_id not in USERS:
        return jsonify({"error": "valid user_id is required"}), 400
    level = data.get("level", "low")
    if level not in ("low", "medium", "high"):
        return jsonify({"error": "level must be low, medium, or high"}), 400
    exposure_id = str(uuid.uuid4())
    record = {
        "id": exposure_id,        "user_id": user_id,
        "level": level,
        "created_at": _now(),
    }
    EXPOSURES[exposure_id] = record
    return jsonify(record), 201


@app.get("/exposures")
def list_exposures():
    user_id = request.args.get("user_id")
    items = list(EXPOSURES.values())
    if user_id:
        items = [e for e in items if e["user_id"] == user_id]
    return jsonify(items)


@app.get("/exposures/<exposure_id>")
def get_exposure(exposure_id):
    record = EXPOSURES.get(exposure_id)
    if not rec:
        return jsonify({"error": "exposure not found"}), 404
    return jsonify(rec)


@app.delete("/exposures/<exposure_id>")
def delete_exposure(exposure_id):
    if exposure_id not in EXPOSURES:
        return jsonify({"error": "exposure not found"}), 404
    del EXPOSURES[exposure_id]
    return "", 204


@app.errorhandler(404)
def not_found(_):
    return jsonify({"error": "not found"}), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=False)
