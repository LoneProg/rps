from flask import Blueprint, render_template, redirect, url_for, flash
from database import get_connection
from gpa import calculate_gpa
from datetime import datetime
import sqlite3

results_bp = Blueprint("results", __name__, url_prefix="/results")


# ── helpers ──────────────────────────────────────────────────────────────────

def _get_student_by_id(student_id):
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM students WHERE id = ?", (student_id,)
        ).fetchone()


def _get_student_scores(student_id):
     """Get all scores for a student with course details."""
     with get_connection() as conn:
         return conn.execute("""
             SELECT 
                 s.id,
                 s.course_id,
                 s.ca_score,
                 s.exam_score,
                 s.total_score,
                 s.grade,
                 s.grade_point,
                 c.course_code,
                 c.course_title,
                 c.credit_unit,
                 c.semester,
                 c.level
             FROM scores s
             JOIN courses c ON s.course_id = c.id
             WHERE s.student_id = ?
             ORDER BY c.level, c.semester, c.course_code
         """, (student_id,)).fetchall()


def _store_result(student_id, course_id, ca_score, exam_score, total_score, 
                  grade, grade_point, gpa, cgpa):
    """Store a single result in the results table."""
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO results 
            (student_id, course_id, ca_score, exam_score, total_score, grade, grade_point, gpa, cgpa, date_generated)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (student_id, course_id, ca_score, exam_score, total_score, 
              grade, grade_point, gpa, cgpa, datetime.now()))


def generate_result(student_id):
    """
    Generate and store result for a student.
    This should be called after scores are finalized.
    """
    student = _get_student_by_id(student_id)
    if student is None:
        return False, "Student not found."
    
    scores = _get_student_scores(student_id)
    if not scores:
        return False, "No scores found for this student."
    
    try:
        gpa_result = calculate_gpa(scores)
        if isinstance(gpa_result, tuple):
            gpa = gpa_result
            cgpa = gpa
        else:
            return False, f"calculate_gpa returned invalid type: {type(gpa_result)}"
    except Exception as e:
        return False, f"Error calculating GPA: {str(e)}"
    
    try:
        # Clear old results for this student
        with get_connection() as conn:
            conn.execute("DELETE FROM results WHERE student_id = ?", (student_id,))
        
        # Store new results
        for score in scores:
            _store_result(
                student_id=student_id,
                course_id=score['course_id'],
                ca_score=score['ca_score'],
                exam_score=score['exam_score'],
                total_score=score['total_score'],
                grade=score['grade'],
                grade_point=score['grade_point'],
                gpa=gpa,
                cgpa=cgpa
            )
        
        return True, f"Result generated successfully. GPA: {gpa}, CGPA: {cgpa}"
    except sqlite3.IntegrityError as e:
        return False, f"Database error: {str(e)}"


def _get_student_result(student_id):
    """Get stored result for a student."""
    with get_connection() as conn:
        return conn.execute("""
            SELECT DISTINCT
                r.student_id,
                r.gpa,
                r.cgpa,
                r.date_generated
            FROM results r
            WHERE r.student_id = ?
            LIMIT 1
        """, (student_id,)).fetchone()


def _get_student_result_details(student_id):
    """Get detailed result breakdown for a student."""
    with get_connection() as conn:
        return conn.execute("""
            SELECT 
                r.id,
                r.ca_score,
                r.exam_score,
                r.total_score,
                r.grade,
                r.grade_point,
                c.course_code,
                c.course_title,
                c.credit_unit,
                c.semester,
                c.level
            FROM results r
            JOIN courses c ON r.course_id = c.id
            WHERE r.student_id = ?
            ORDER BY c.level, c.semester, c.course_code
        """, (student_id,)).fetchall()


# ── routes ───────────────────────────────────────────────────────────────────

@results_bp.route("/<int:student_id>")
def view_result(student_id):
    student = _get_student_by_id(student_id)
    if student is None:
        flash("Student not found.", "error")
        return redirect(url_for("students.index"))
    
    # Try to get existing results, if not found, generate from scores
    result_header = _get_student_result(student_id)
    result_details = _get_student_result_details(student_id)
    
    if not result_details:
        # Auto-generate results from scores if they don't exist
        success, message = generate_result(student_id)
        if success:
            # Fetch the newly generated results
            result_header = _get_student_result(student_id)
            result_details = _get_student_result_details(student_id)
        else:
            flash(f"Cannot generate results: {message}", "error")
            return redirect(url_for("students.index"))
    
    gpa = result_header['gpa'] if result_header else 0.0
    cgpa = result_header['cgpa'] if result_header else 0.0
    
    # Calculate total credits and cumulative grade points
    total_credits = 0
    cumulative_gp = 0.0
    
    for result in result_details:
        total_credits += result['credit_unit']
        cumulative_gp += result['grade_point'] * result['credit_unit']
    
    return render_template(
        "results/view.html",
        student=student,
        results=result_details,
        gpa=gpa,
        cgpa=cgpa,
        total_credits=total_credits,
        cumulative_gp=cumulative_gp,
    )


@results_bp.route("/generate/<int:student_id>", methods=["POST"])
def generate(student_id):
    """Generate result for a student and redirect to view."""
    success, message = generate_result(student_id)
    
    if success:
        flash(message, "success")
        return redirect(url_for("results.view_result", student_id=student_id))
    else:
        flash(message, "error")
        return redirect(url_for("students.index"))
