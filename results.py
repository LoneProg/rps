from flask import Blueprint, render_template, redirect, url_for, flash
from database import get_connection

results_bp = Blueprint("results", __name__, url_prefix="/results")


# ── helpers ──────────────────────────────────────────────────────────────────

def _get_student_by_id(student_id: int):
    """Fetch student record."""
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM students WHERE id = ?", (student_id,)
        ).fetchone()


def _get_student_results(student_id: int):
    """Fetch all results for a student with full details, ordered by semester and course."""
    with get_connection() as conn:
        return conn.execute("""
            SELECT s.id, s.ca_score, s.exam_score, s.total_score, s.grade, s.grade_point,
                   c.course_code, c.course_title, c.credit_unit, c.semester
            FROM scores s
            JOIN courses c ON s.course_id = c.id
            WHERE s.student_id = ?
            ORDER BY c.semester, c.course_code
        """, (student_id,)).fetchall()


def _get_student_results_by_semester(student_id: int):
    """Fetch results grouped by semester."""
    with get_connection() as conn:
        results = conn.execute("""
            SELECT s.id, s.ca_score, s.exam_score, s.total_score, s.grade, s.grade_point,
                   c.course_code, c.course_title, c.credit_unit, c.semester
            FROM scores s
            JOIN courses c ON s.course_id = c.id
            WHERE s.student_id = ?
            ORDER BY c.semester, c.course_code
        """, (student_id,)).fetchall()
    
    # Group by semester
    semesters = {}
    for result in results:
        sem = result["semester"]
        if sem not in semesters:
            semesters[sem] = []
        semesters[sem].append(result)
    
    return semesters


def _calculate_gpa(results_list):
    """Calculate GPA from a list of course results."""
    if not results_list:
        return 0.0
    
    total_grade_point_credit = sum(r["grade_point"] * r["credit_unit"] for r in results_list)
    total_credit = sum(r["credit_unit"] for r in results_list)
    
    if total_credit == 0:
        return 0.0
    
    return round(total_grade_point_credit / total_credit, 2)


def _calculate_cgpa(semesters_dict):
    """
    Calculate CGPA (Cumulative GPA) based on school standards.
    - If 1 semester: CGPA = GPA of that semester
    - If 2+ semesters: CGPA = weighted average of semester GPAs
    """
    if not semesters_dict:
        return 0.0
    
    num_semesters = len(semesters_dict)
    
    if num_semesters == 1:
        # Single semester: CGPA = GPA of that semester
        results = list(semesters_dict.values())[0]
        return _calculate_gpa(results)
    else:
        # Multiple semesters: Calculate weighted average using school standard
        # CGPA = sum(semester_GPA × semester_credit_units) / total_credit_units
        total_gp_weighted = 0.0
        total_credits = 0
        
        for sem, results in semesters_dict.items():
            sem_gpa = _calculate_gpa(results)
            sem_credits = sum(r["credit_unit"] for r in results)
            total_gp_weighted += sem_gpa * sem_credits
            total_credits += sem_credits
        
        if total_credits == 0:
            return 0.0
        
        return round(total_gp_weighted / total_credits, 2)


def _get_cumulative_stats(results_list):
    """Calculate cumulative statistics from results list."""
    if not results_list:
        return {"total_credits": 0, "cumulative_gp": 0.0}
    
    total_credits = sum(r["credit_unit"] for r in results_list)
    cumulative_gp = sum(r["grade_point"] * r["credit_unit"] for r in results_list)
    
    return {
        "total_credits": total_credits,
        "cumulative_gp": round(cumulative_gp, 2)
    }


# ── routes ───────────────────────────────────────────────────────────────────

@results_bp.route("/<int:student_id>")
def view_results(student_id):
    student = _get_student_by_id(student_id)
    if student is None:
        flash("Student not found.", "error")
        return redirect(url_for("students.index"))

    # Get all results
    results = _get_student_results(student_id)
    
    # Get results grouped by semester for CGPA calculation
    semesters = _get_student_results_by_semester(student_id)
    
    # Calculate GPA (overall GPA for all courses)
    gpa = _calculate_gpa(results)
    
    # Calculate CGPA (cumulative GPA across all semesters)
    cgpa = _calculate_cgpa(semesters)
    
    # Get cumulative statistics
    stats = _get_cumulative_stats(results)
    
    return render_template(
        "results/view.html",
        student=student,
        results=results,
        gpa=gpa,
        cgpa=cgpa,
        total_credits=stats["total_credits"],
        cumulative_gp=stats["cumulative_gp"],
    )
