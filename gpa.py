from flask import Blueprint, render_template, redirect, url_for, flash
from database import get_connection

gpa_bp = Blueprint("gpa", __name__, url_prefix="/gpa")


# ── helpers ──────────────────────────────────────────────────────────────────

def _get_student_by_id(student_id: int):
    """Fetch student record."""
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM students WHERE id = ?", (student_id,)
        ).fetchone()


def _get_student_scores(student_id: int):
    """Fetch all scores for a student with course details."""
    with get_connection() as conn:
        return conn.execute("""
            SELECT s.id, s.total_score, s.grade, s.grade_point,
                   c.course_code, c.credit_unit
            FROM scores s
            JOIN courses c ON s.course_id = c.id
            WHERE s.student_id = ?
            ORDER BY c.course_code
        """, (student_id,)).fetchall()


def calculate_gpa(scores):
    """Calculate GPA from scores list."""
    if not scores:
        return 0.0
    
    total_grade_point_credit = sum(s["grade_point"] * s["credit_unit"] for s in scores)
    total_credit = sum(s["credit_unit"] for s in scores)
    
    if total_credit == 0:
        return 0.0
    
    return total_grade_point_credit / total_credit


# ── routes ───────────────────────────────────────────────────────────────────

@gpa_bp.route("/<int:student_id>")
def view_gpa(student_id):
    student = _get_student_by_id(student_id)
    if student is None:
        flash("Student not found.", "error")
        return redirect(url_for("students.index"))

    scores = _get_student_scores(student_id)
    gpa = calculate_gpa(scores)
    cgpa = gpa  # For now, GPA = CGPA (single dataset)

    return render_template(
        "gpa/view.html",
        student=student,
        scores=scores,
        gpa=gpa,
        cgpa=cgpa,
    )
