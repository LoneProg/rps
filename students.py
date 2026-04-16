from flask import Blueprint, render_template, request, redirect, url_for, flash
from database import get_connection
import sqlite3

students_bp = Blueprint("students", __name__, url_prefix="/students")

LEVELS = ["100", "200", "300", "400", "500"]


# ── helpers ──────────────────────────────────────────────────────────────────

def _get_all_students():
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM students ORDER BY full_name"
        ).fetchall()


def _insert_student(full_name: str, matric_number: str,
                    department: str, level: str) -> None:
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO students (full_name, matric_number, department, level)
               VALUES (?, ?, ?, ?)""",
            (full_name.strip(), matric_number.strip(),
             department.strip(), level.strip()),
        )


def _get_student_by_id(student_id: int):
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM students WHERE id = ?", (student_id,)
        ).fetchone()


def _update_student(student_id: int, full_name: str,
                    matric_number: str, department: str, level: str) -> None:
    with get_connection() as conn:
        conn.execute(
            """UPDATE students
               SET full_name=?, matric_number=?, department=?, level=?
               WHERE id=?""",
            (full_name.strip(), matric_number.strip(),
             department.strip(), level.strip(), student_id),
        )


def _delete_student(student_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM students WHERE id = ?", (student_id,))


# ── routes ───────────────────────────────────────────────────────────────────

@students_bp.route("/", methods=["GET", "POST"])
def index():
    errors = {}

    if request.method == "POST":
        full_name     = request.form.get("full_name", "").strip()
        matric_number = request.form.get("matric_number", "").strip()
        department    = request.form.get("department", "").strip()
        level         = request.form.get("level", "").strip()

        # simple server-side validation
        if not full_name:
            errors["full_name"] = "Full name is required."
        if not matric_number:
            errors["matric_number"] = "Matric number is required."
        if not department:
            errors["department"] = "Department is required."
        if level not in LEVELS:
            errors["level"] = "Select a valid level."

        if not errors:
            try:
                _insert_student(full_name, matric_number, department, level)
                flash(f"Student '{full_name}' added successfully.", "success")
                return redirect(url_for("students.index"))
            except sqlite3.IntegrityError:
                errors["matric_number"] = "Matric number already exists."

        # re-render form with errors + previously typed values
        return render_template(
            "students/index.html",
            students=_get_all_students(),
            levels=LEVELS,
            form=request.form,
            errors=errors,
        )

    return render_template(
        "students/index.html",
        students=_get_all_students(),
        levels=LEVELS,
        form={},
        errors={},
    )


# ── edit ─────────────────────────────────────────────────────────────────────

@students_bp.route("/edit/<int:student_id>", methods=["GET", "POST"])
def edit(student_id):
    student = _get_student_by_id(student_id)
    if student is None:
        flash("Student not found.", "error")
        return redirect(url_for("students.index"))

    errors = {}

    if request.method == "POST":
        full_name     = request.form.get("full_name", "").strip()
        matric_number = request.form.get("matric_number", "").strip()
        department    = request.form.get("department", "").strip()
        level         = request.form.get("level", "").strip()

        if not full_name:
            errors["full_name"] = "Full name is required."
        if not matric_number:
            errors["matric_number"] = "Matric number is required."
        if not department:
            errors["department"] = "Department is required."
        if level not in LEVELS:
            errors["level"] = "Select a valid level."

        if not errors:
            try:
                _update_student(student_id, full_name, matric_number, department, level)
                flash(f"Student '{full_name}' updated successfully.", "success")
                return redirect(url_for("students.index"))
            except sqlite3.IntegrityError:
                errors["matric_number"] = "Matric number already taken by another student."

        return render_template(
            "students/edit.html",
            student=student,
            levels=LEVELS,
            form=request.form,
            errors=errors,
        )

    # GET — pre-fill form from DB row
    return render_template(
        "students/edit.html",
        student=student,
        levels=LEVELS,
        form=dict(student),    # dict so Jinja2 .get() works correctly
        errors={},
    )


# ── delete ────────────────────────────────────────────────────────────────────

@students_bp.route("/delete/<int:student_id>", methods=["POST"])
def delete(student_id):
    student = _get_student_by_id(student_id)
    if student is None:
        flash("Student not found.", "error")
        return redirect(url_for("students.index"))

    name = student["full_name"]
    _delete_student(student_id)
    flash(f"Student '{name}' deleted.", "success")
    return redirect(url_for("students.index"))
