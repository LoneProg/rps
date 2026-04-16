# RPS (Result Processing System) Project Guidelines

## Project Overview

Educational Flask CRUD application for academic result/student management. Core features:
- **Student Management**: CRUD operations for student records (name, matric number, department, level)
- **Course Management**: CRUD operations for courses (code, title, credit units, semester, level)
- **Database**: SQLite with parameterized queries and foreign key constraints
- **Architecture**: Lightweight, flat structure with raw SQL queries (no ORM)

## Code Style

### Python Conventions
- **Helper functions**: Prefix with `_` (e.g., `_get_all_students()`) to indicate internal use
- **Constants**: Module-level globals in ALL_CAPS (e.g., `LEVELS`, `SEMESTERS`, `CREDIT_UNITS`)
- **Validation**: Server-side form validation with error messages passed to templates
- **Database safety**: Always use parameterized queries (`?` placeholders), never string interpolation

### Flask/Jinja2 Templates
- **Base layout**: [templates/base.html](../templates/base.html) provides styling and structure for all pages
- **Template naming**: Organize by blueprint (e.g., `templates/students/`, `templates/courses/`)
- **Error display**: Flash messages for user feedback; validation errors as dictionaries passed to template forms
- **Unique fields**: matric_number (students) and course_code (courses) must be validated as unique before insertion

## Architecture

**Key Files & Responsibilities** (see [workspace structure](../../) for complete layout):
- [app.py](../app.py): Flask entry point, blueprint registration, root redirect to `/students/`
- [database.py](../database.py): SQLite initialization, schema creation, connection management
- [students.py](../students.py): Student CRUD blueprint (`/students` routes with validation)
- [courses.py](../courses.py): Course read & create blueprint (`/courses` routes; no edit/delete yet)
- [students/index.html](../templates/students/index.html): Students Page to add, view, edit and delete students
- [students/edit.html](../templates/students/edit.html): Page to edit a student information.
- [courses/index.html](../templates/courses/index.html): Page to add, view, edit, delete courses.

**Database Schema**:
- `students`: id (PK), full_name, matric_number (unique), department, level
- `courses`: id (PK), course_code (unique), course_title, credit_unit (1–6), semester, level
- **Relationships**: Currently none—both are independent entities (no enrollment table yet)

**Data Flow**:
1. Routes receive form data
2. Server-side validation checks constraints (uniqueness, length, format, ranges)
3. Database operations use parameterized queries with error handling
4. Flash messages or error dictionaries returned to templates for display

## Build and Test

### Run the Application
```bash
python3 app.py
```
- Auto-initializes SQLite database (`rps.db`) on startup via `init_db()`
- Runs on `http://localhost:5000` with debug mode enabled
- Root route (`/`) redirects to `/students/` by default

### Database Reset
To reset the database during development, delete `rps.db` and restart the application.

### No Test Framework
Currently no automated tests. Consider adding test suite if expanding features.

## Conventions & Development Notes

### Validation Patterns
- **Unique constraints**: Checked before INSERT to prevent duplicate matric_number or course_code
- **Range validation**: credit_unit must be 1–6; level is restricted to defined academic levels
- **Error handling**: Query errors gracefully 404 if record not found; form validation returns error dict to template for inline display

### Configuration Gotchas
- **Secret key**: Hardcoded as `"rps-dev-secret-key"` in [app.py](../app.py)—change in production
- **Debug mode**: Enabled in [app.py](../app.py)—disable in production
- **No environment variables**: Configuration not externalized; requires code changes for deployments
- **Foreign keys**: `PRAGMA foreign_keys = ON` in [database.py](../database.py) enforces referential integrity

### Incomplete Features
- **Courses**: No edit/delete routes (read-only feature for viewing available courses)
- **Enrollment**: No student-course relationship table or enrollment tracking yet
- **Old files**: `students.py_old`, `base.html_old`, `index.html_old` are backup versions—safe to ignore/delete

### Common Development Tasks
- **Add a new field to students/courses**: Update schema in `init_db()`, add form input in template, update validation logic in blueprint
- **Create a new CRUD route**: Follow patterns in [students.py](../students.py) (list, create, edit, delete)
- **Add validation**: Use existing validator patterns in form handlers (e.g., uniqueness checks before INSERT)
- **Modify templates**: Keep styling consistent with [templates/base.html](../templates/base.html) and use same form patterns

### Production Readiness
Not production-ready out of the box. Before deploying, address:
- Externalize secret key and debug mode to environment variables
- Add logging (currently print-only)
- Implement automated tests
- Add enrollment/relationship features if needed
- Review SQL injection attack surface (currently safe via parameterized queries)
