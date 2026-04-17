from flask import Blueprint, render_template, request, redirect, url_for, flash
from database import get_connection
import sqlite3

scores_bp = Blueprint("scores", __name__, url_prefix="/scores")


# ── grading logic ────────────────────────────────────────────────────────────

def calculate_grade(total_score):
    """Convert numeric score (0-100) to letter grade and grade point."""
    if total_score >= 70:
        return ("A", 5.0)
    elif total_score >= 60:
        return ("B", 4.0)
    elif total_score >= 50:
        return ("C", 3.0)
    elif total_score >= 45:
        return ("D", 2.0)
    elif total_score >= 40:
        return ("E", 1.0)
    else:
        return ("F", 0.0)


# ── helpers ──────────────────────────────────────────────────────────────────

def _get_all_scores():
    """Fetch all scores with student and course details."""
    with get_connection() as conn:
        return conn.execute("""
            SELECT s.id, s.student_id, s.course_id, s.ca_score, s.exam_score,
                   s.total_score, s.grade, s.grade_point,
                   st.full_name, st.matric_number,
                   c.course_code, c.course_title, c.credit_unit
            FROM scores s
            JOIN students st ON s.student_id = st.id
            JOIN courses c ON s.course_id = c.id
            ORDER BY st.full_name, c.course_code
        """).fetchall()


def _get_all_students():
    """Fetch all students for dropdown."""
    with get_connection() as conn:
        return conn.execute(
            "SELECT id, full_name, matric_number FROM students ORDER BY full_name"
        ).fetchall()


def _get_all_courses():
    """Fetch all courses for dropdown."""
    with get_connection() as conn:
        return conn.execute(
            "SELECT id, course_code, course_title FROM courses ORDER BY course_code"
        ).fetchall()


def _insert_score(student_id: int, course_id: int, ca_score: int, exam_score: int) -> None:
    """Insert a new score record with calculated total, grade, and grade point."""
    total_score = ca_score + exam_score
    grade, grade_point = calculate_grade(total_score)
    
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO scores (student_id, course_id, ca_score, exam_score, total_score, grade, grade_point)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (student_id, course_id, ca_score, exam_score, total_score, grade, grade_point),
        )


def _get_score_by_id(score_id: int):
    """Fetch a single score record."""
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM scores WHERE id = ?", (score_id,)
        ).fetchone()


def _update_score(score_id: int, student_id: int, course_id: int, ca_score: int, exam_score: int) -> None:
    """Update a score record with recalculated total, grade, and grade point."""
    total_score = ca_score + exam_score
    grade, grade_point = calculate_grade(total_score)
    
    with get_connection() as conn:
        conn.execute(
            """UPDATE scores
               SET student_id=?, course_id=?, ca_score=?, exam_score=?, total_score=?, grade=?, grade_point=?
               WHERE id=?""",
            (student_id, course_id, ca_score, exam_score, total_score, grade, grade_point, score_id),
        )


def _delete_score(score_id: int) -> None:
    """Delete a score record."""
    with get_connection() as conn:
        conn.execute("DELETE FROM scores WHERE id = ?", (score_id,))


# ── routes ───────────────────────────────────────────────────────────────────

@scores_bp.route("/", methods=["GET", "POST"])
def index():
    errors = {}

    if request.method == "POST":
        try:
            student_id = int(request.form.get("student_id", 0))
            course_id = int(request.form.get("course_id", 0))
            ca_score = int(request.form.get("ca_score", -1))
            exam_score = int(request.form.get("exam_score", -1))
        except ValueError:
            errors["input"] = "All fields must be valid numbers."
            student_id = course_id = ca_score = exam_score = 0

        if student_id <= 0:
            errors["student_id"] = "Select a valid student."
        if course_id <= 0:
            errors["course_id"] = "Select a valid course."
        if not (0 <= ca_score <= 30):
            errors["ca_score"] = "CA score must be between 0 and 30."
        if not (0 <= exam_score <= 70):
            errors["exam_score"] = "Exam score must be between 0 and 70."

        if not errors:
            try:
                _insert_score(student_id, course_id, ca_score, exam_score)
                flash("Score added successfully.", "success")
                return redirect(url_for("scores.index"))
            except sqlite3.IntegrityError:
                errors["duplicate"] = "This student already has a score for this course."

        return render_template(
            "scores/index.html",
            scores=_get_all_scores(),
            students=_get_all_students(),
            courses=_get_all_courses(),
            form=request.form,
            errors=errors,
        )

    return render_template(
        "scores/index.html",
        scores=_get_all_scores(),
        students=_get_all_students(),
        courses=_get_all_courses(),
        form={},
        errors={},
    )


@scores_bp.route("/edit/<int:score_id>", methods=["GET", "POST"])
def edit(score_id):
    score = _get_score_by_id(score_id)
    if score is None:
        flash("Score not found.", "error")
        return redirect(url_for("scores.index"))

    errors = {}

    if request.method == "POST":
        try:
            student_id = int(request.form.get("student_id", 0))
            course_id = int(request.form.get("course_id", 0))
            ca_score = int(request.form.get("ca_score", -1))
            exam_score = int(request.form.get("exam_score", -1))
        except ValueError:
            errors["input"] = "All fields must be valid numbers."
            student_id = course_id = ca_score = exam_score = 0

        if student_id <= 0:
            errors["student_id"] = "Select a valid student."
        if course_id <= 0:
            errors["course_id"] = "Select a valid course."
        if not (0 <= ca_score <= 30):
            errors["ca_score"] = "CA score must be between 0 and 30."
        if not (0 <= exam_score <= 70):
            errors["exam_score"] = "Exam score must be between 0 and 70."

        if not errors:
            try:
                _update_score(score_id, student_id, course_id, ca_score, exam_score)
                flash("Score updated successfully.", "success")
                return redirect(url_for("scores.index"))
            except sqlite3.IntegrityError:
                errors["duplicate"] = "This student already has a score for this course."

        return render_template(
            "scores/edit.html",
            score=score,
            students=_get_all_students(),
            courses=_get_all_courses(),
            form=request.form,
            errors=errors,
        )

    return render_template(
        "scores/edit.html",
        score=score,
        students=_get_all_students(),
        courses=_get_all_courses(),
        form=dict(score),
        errors={},
    )


@scores_bp.route("/delete/<int:score_id>", methods=["POST"])
def delete(score_id):
    score = _get_score_by_id(score_id)
    if score is None:
        flash("Score not found.", "error")
        return redirect(url_for("scores.index"))

    _delete_score(score_id)
    flash("Score deleted.", "success")
    return redirect(url_for("scores.index"))
