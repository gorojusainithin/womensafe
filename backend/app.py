from flask import Flask, request, jsonify, send_from_directory
import joblib
import logging
import os
import time
from chatbot import ask_ai

app = Flask(__name__)

# Where to save SOS evidence (video + photos)
SOS_EVIDENCE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sos_evidence")
os.makedirs(SOS_EVIDENCE_DIR, exist_ok=True)

# Path to frontend (when running from project root: python backend/app.py)
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend")
FRONTEND_DIR = os.path.normpath(os.path.abspath(FRONTEND_DIR))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load model once at startup
try:
    model = joblib.load("risk_model.pkl")
    logger.info("✓ ML model loaded successfully")
except Exception as e:
    logger.warning("risk_model.pkl not found or failed to load. /predict will return dummy responses. (%s)", e)
    model = None

# Demo Emergency Contacts
CONTACTS = ["parent@gmail.com", "friend@gmail.com"]

# Alert System (Demo)
def send_alert(lat, lng):
    link = f"https://maps.google.com/?q={lat},{lng}"
    # In production, send SMS/email. Here we just log.
    logger.info("ALERT SENT: %s", link)

# Predict Risk
@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json(silent=True) or {}
    if model is None:
        return jsonify({"risk": 0, "message": "Model not loaded"}), 503

    try:
        light = float(data.get("light", 0.5))
        crowd = float(data.get("crowd", 0.5))
        crime = float(data.get("crime", 0.5))
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid input: light, crowd, crime must be numbers"}), 400

    x = [[light, crowd, crime]]
    try:
        risk_score = int(model.predict(x)[0])
    except Exception:
        logger.exception("Model prediction failed")
        return jsonify({"error": "Prediction error"}), 500

    return jsonify({"risk": risk_score})

# AI Chat
@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    msg = (data.get("msg") or "").strip()
    if not msg:
        return jsonify({"error": "Message cannot be empty"}), 400

    reply = ask_ai(msg)
    return jsonify({"reply": reply})

# SOS: send location to emergency contacts
@app.route("/sos", methods=["POST"])
def sos():
    data = request.get_json(silent=True) or {}
    try:
        lat = float(data.get("lat", 0))
        lng = float(data.get("lng", 0))
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid coordinates"}), 400

    send_alert(lat, lng)
    return jsonify({"status": "sent"})

# SOS evidence: receive video + front/back photos, save and notify contacts
@app.route("/sos_evidence", methods=["POST"])
def sos_evidence():
    try:
        lat = float(request.form.get("lat", 0))
        lng = float(request.form.get("lng", 0))
    except (TypeError, ValueError):
        lat, lng = 0, 0

    prefix = time.strftime("%Y%m%d_%H%M%S", time.gmtime())
    saved = []

    if "video" in request.files:
        f = request.files["video"]
        if f and (getattr(f, "filename", None) or getattr(f, "content_length", 0)):
            ext = "webm" if (f.content_type and "webm" in (f.content_type or "")) else "mp4"
            path = os.path.join(SOS_EVIDENCE_DIR, f"{prefix}_sos_video.{ext}")
            f.save(path)
            saved.append(path)

    if "photo_front" in request.files:
        f = request.files["photo_front"]
        if f and (getattr(f, "filename", None) or getattr(f, "content_length", 0)):
            path = os.path.join(SOS_EVIDENCE_DIR, f"{prefix}_photo_front.jpg")
            f.save(path)
            saved.append(path)

    if "photo_back" in request.files:
        f = request.files["photo_back"]
        if f and (getattr(f, "filename", None) or getattr(f, "content_length", 0)):
            path = os.path.join(SOS_EVIDENCE_DIR, f"{prefix}_photo_back.jpg")
            f.save(path)
            saved.append(path)

    send_alert(lat, lng)
    logger.info("SOS evidence saved: %s (location %.4f, %.4f)", saved, lat, lng)
    return jsonify({"status": "sent", "saved": len(saved)})

# Serve frontend at /
@app.route("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")

@app.route("/<path:filename>")
def frontend_static(filename):
    """Serve frontend static files (CSS, JS, HTML)."""
    return send_from_directory(FRONTEND_DIR, filename)

if __name__ == "__main__":
    # Keep debug off and disable reloader to avoid duplicate logs during development
    app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)
