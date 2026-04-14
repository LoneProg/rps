from flask import Flask, redirect, url_for
from database import init_db
from students import students_bp
from courses import courses_bp

app = Flask(__name__)
app.secret_key = "rps-dev-secret-key"   # change in production

# ── register blueprints ───────────────────────────────────────────────────────
app.register_blueprint(students_bp)
app.register_blueprint(courses_bp)


# ── root redirect ─────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return redirect(url_for("students.index"))
    

# ── bootstrap ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
