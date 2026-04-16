---
description: "Develop a new RPS feature following the Flask/SQLite modular monolithic architecture"
name: "RPS Feature Development"
argument-hint: "Feature description (e.g., 'Add enrollment management', 'Edit courses')"
agent: "agent"
---

You are building a Flask + SQLite + server-rendered HTML application called **Result Processing System (RPS)**.

## Architecture Constraints

**Use:**
- Flask for routing and backend logic
- SQLite with **raw SQL** (no ORM)
- Jinja2 templates for server-rendered HTML
- Parameterized queries (`?` placeholders) for all database operations

**Do NOT:**
- Use React, Vue, APIs, or frontend frameworks
- Use string interpolation in SQL queries
- Introduce unnecessary complexity
- Add frontend build steps

## Project Structure

Reference [copilot-instructions.md](../copilot-instructions.md) for complete guidelines:
- Each feature is a Flask blueprint in its own file (e.g., `students.py`, `courses.py`)
- Database schema is defined in `database.py` with `init_db()`
- Templates are organized by blueprint in `templates/<blueprint>/`
- `templates/base.html` is the shared base layout—extend it for all pages

## Code Conventions

**Python:**
- Helper functions prefixed with `_` (e.g., `_validate_student()`)
- Constants in ALL_CAPS at module level (e.g., `LEVELS`, `SEMESTERS`)
- Server-side validation with error messages passed to templates
- Unique field validation before INSERT (matric_number, course_code)

**Jinja2 Templates:**
- Always extend `base.html`
- Form validation errors as dictionaries passed to template
- Flash messages for user feedback
- Use HTML buttons for actions (Edit/Delete with ✏️ 🗑️ Unicode icons)

## UI Rules

- **Simple, clean HTML** — avoid excessive styling
- **Minimal CSS** — inline `<style>` blocks or shared in `base.html`
- **Buttons for actions** — no modals or JavaScript required
- **Unicode icons** — use `✏️` for edit, `🗑️` for delete, `➕` for add

## Engineering Rules

- **Each feature must be fully working** — no incomplete code
- **Preserve existing functionality** — never break previous features
- **Use POST for mutations** — create/update/delete operations
- **All database queries use parameterized queries** — security and safety
- **Error handling** — return 404 if record not found; validation errors to template

## Navigation Rule

- Root route `/` **must redirect** to `/students/`

## Development Workflow

1. **Identify the feature** — what CRUD operation or view is needed?
2. **Update database schema** (if needed) in `database.py` → run app to init
3. **Create/update blueprint** in `<feature>.py` with validation and routes
4. **Create/update templates** extending `base.html`
5. **Test in browser** at `http://localhost:5000`
6. **Verify**: No broken existing features, all constraints followed

**When stuck**: Check existing patterns in `students.py` or `/templates/students/`.
