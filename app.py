from flask import Flask, redirect, url_for, jsonify
from database import init_db
from students import students_bp
from courses import courses_bp
from scores import scores_bp
from gpa import gpa_bp
from results import results_bp
import os

app = Flask(__name__, static_folder='static', static_url_path='/static')
app.secret_key = os.environ.get("SECRET_KEY", "rps-dev-secret-key")

# ── register blueprints ───────────────────────────────────────────────────────
app.register_blueprint(students_bp)
app.register_blueprint(courses_bp)
app.register_blueprint(scores_bp)
app.register_blueprint(gpa_bp)
app.register_blueprint(results_bp)


# ── health check (for Render monitoring) ──────────────────────────────────────
@app.route("/health")
def health_check():
    """Health check endpoint for Render uptime monitoring."""
    return jsonify({"status": "ok", "service": "RPS"}), 200


# ── root redirect ─────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return redirect(url_for("students.index"))


# ── bootstrap ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    init_db()
    # Get port from environment variable or default to 5000
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=False, host="0.0.0.0", port=port)