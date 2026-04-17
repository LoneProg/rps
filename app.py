from flask import Flask, redirect, url_for
from database import init_db
from students import students_bp
from courses import courses_bp
from scores import scores_bp
from gpa import gpa_bp
from results import results_bp

app = Flask(__name__)
app.secret_key = "rps-dev-secret-key"

# ── register blueprints ───────────────────────────────────────────────────────
app.register_blueprint(students_bp)
app.register_blueprint(courses_bp)
app.register_blueprint(scores_bp)
app.register_blueprint(gpa_bp)
app.register_blueprint(results_bp)


# ── root redirect ─────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return redirect(url_for("students.index"))


# ── bootstrap ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)