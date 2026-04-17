from flask import Blueprint, render_template, request, redirect, url_for, flash
from database import get_connection
import sqlite3

courses_bp = Blueprint("courses", __name__, url_prefix="/courses")

SEMESTERS    = ["First", "Second"]
LEVELS       = ["100", "200", "300", "400", "500"]
CREDIT_UNITS = [1, 2, 3, 4, 5, 6]


# ── helpers ──────────────────────────────────────────────────────────────────

def _get_all_courses():
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM courses ORDER BY level, semester, course_code"
        ).fetchall()


def _insert_course(course_code: str, course_title: str,
                   credit_unit: int, semester: str, level: str) -> None:
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO courses (course_code, course_title, credit_unit, semester, level)
               VALUES (?, ?, ?, ?, ?)""",
            (course_code.strip().upper(), course_title.strip(),
             credit_unit, semester, level),
        )


def _get_course_by_id(course_id: int):
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM courses WHERE id = ?", (course_id,)
        ).fetchone()


def _update_course(course_id: int, course_code: str, course_title: str,
                   credit_unit: int, semester: str, level: str) -> None:
    with get_connection() as conn:
        conn.execute(
            """UPDATE courses
               SET course_code=?, course_title=?, credit_unit=?, semester=?, level=?
               WHERE id=?""",
            (course_code.strip().upper(), course_title.strip(),
             credit_unit, semester, level, course_id),
        )


def _delete_course(course_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM courses WHERE id = ?", (course_id,))


# ── routes ───────────────────────────────────────────────────────────────────

@courses_bp.route("/", methods=["GET", "POST"])
def index():
    errors = {}

    if request.method == "POST":
        course_code  = request.form.get("course_code",  "").strip().upper()
        course_title = request.form.get("course_title", "").strip()
        semester     = request.form.get("semester",     "").strip()
        level        = request.form.get("level",        "").strip()

        try:
            credit_unit = int(request.form.get("credit_unit", 0))
            if credit_unit not in CREDIT_UNITS:
                raise ValueError
        except ValueError:
            credit_unit = 0
            errors["credit_unit"] = "Select a valid credit unit (1–6)."

        if not course_code:
            errors["course_code"] = "Course code is required."
        if not course_title:
            errors["course_title"] = "Course title is required."
        if semester not in SEMESTERS:
            errors["semester"] = "Select a valid semester."
        if level not in LEVELS:
            errors["level"] = "Select a valid level."

        if not errors:
            try:
                _insert_course(course_code, course_title, credit_unit, semester, level)
                flash(f"Course '{course_code}' added successfully.", "success")
                return redirect(url_for("courses.index"))
            except sqlite3.IntegrityError:
                errors["course_code"] = f"Course code '{course_code}' already exists."

        return render_template(
            "courses/index.html",
            courses=_get_all_courses(),
            semesters=SEMESTERS,
            levels=LEVELS,
            credit_units=CREDIT_UNITS,
            form=request.form,
            errors=errors,
        )

    return render_template(
        "courses/index.html",
        courses=_get_all_courses(),
        semesters=SEMESTERS,
        levels=LEVELS,
        credit_units=CREDIT_UNITS,
        form={},
        errors={},
    )


@courses_bp.route("/edit/<int:course_id>", methods=["GET", "POST"])
def edit(course_id):
    course = _get_course_by_id(course_id)
    if course is None:
        flash("Course not found.", "error")
        return redirect(url_for("courses.index"))

    errors = {}

    if request.method == "POST":
        course_code  = request.form.get("course_code",  "").strip().upper()
        course_title = request.form.get("course_title", "").strip()
        semester     = request.form.get("semester",     "").strip()
        level        = request.form.get("level",        "").strip()

        try:
            credit_unit = int(request.form.get("credit_unit", 0))
            if credit_unit not in CREDIT_UNITS:
                raise ValueError
        except ValueError:
            credit_unit = 0
            errors["credit_unit"] = "Select a valid credit unit (1–6)."

        if not course_code:
            errors["course_code"] = "Course code is required."
        if not course_title:
            errors["course_title"] = "Course title is required."
        if semester not in SEMESTERS:
            errors["semester"] = "Select a valid semester."
        if level not in LEVELS:
            errors["level"] = "Select a valid level."

        if not errors:
            try:
                _update_course(course_id, course_code, course_title, credit_unit, semester, level)
                flash(f"Course '{course_code}' updated successfully.", "success")
                return redirect(url_for("courses.index"))
            except sqlite3.IntegrityError:
                errors["course_code"] = f"Course code '{course_code}' already taken by another course."

        return render_template(
            "courses/edit.html",
            course=course,
            semesters=SEMESTERS,
            levels=LEVELS,
            credit_units=CREDIT_UNITS,
            form=request.form,
            errors=errors,
        )

    return render_template(
        "courses/edit.html",
        course=course,
        semesters=SEMESTERS,
        levels=LEVELS,
        credit_units=CREDIT_UNITS,
        form=dict(course),
        errors={},
    )


@courses_bp.route("/delete/<int:course_id>", methods=["POST"])
def delete(course_id):
    course = _get_course_by_id(course_id)
    if course is None:
        flash("Course not found.", "error")
        return redirect(url_for("courses.index"))

    code = course["course_code"]
    _delete_course(course_id)
    flash(f"Course '{code}' deleted.", "success")
    return redirect(url_for("courses.index"))
