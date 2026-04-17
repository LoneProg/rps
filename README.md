# RPS - Result Processing System

A simple, educational web application for managing student records, courses, grades, and academic results. Built with **Flask** (a Python web framework) and **SQLite** (a database).

---

## 🎯 What This Project Does

- **Manage Students**: Add, view, edit, and delete student information (name, ID number, department, level)
- **Manage Courses**: Add and view courses with credit units, semesters, and academic levels
- **Record Grades**: Enter student scores (CA and exam), which are automatically converted to letter grades
- **Calculate GPA**: Automatically calculates each student's GPA (Grade Point Average) for a semester
- **Calculate CGPA**: Calculates cumulative GPA across multiple semesters following school standards
- **View Results**: Generate official result sheets showing all courses, grades, and performance metrics

---

## 📁 Project Structure Explained

### Root Files

```
app.py                 → The main entry point - starts the whole application
database.py            → Sets up and manages the database (where data is stored)
requirements.txt       → Lists all Python packages needed for this project
```

### Blueprint Files (Feature Modules)

```
students.py            → Handles student management (add, edit, delete, view students)
courses.py             → Handles course management (add, view courses)
scores.py              → Handles grade entry and score calculations
results.py             → Generates result sheets and calculates GPA/CGPA
gpa.py                 → Calculates GPA (reusable helper)
```

### Templates Folder (`templates/`)

HTML files that create the web pages users see. Organized by feature:

```
templates/
├── base.html           → The main layout template - included in all pages
├── students/
│   ├── index.html      → Student list page (view all, add new, edit, delete)
│   └── edit.html       → Form to edit a single student
├── courses/
│   ├── index.html      → Course list page (view all, add new)
│   └── edit.html       → Form to edit a course
├── scores/
│   ├── index.html      → Score entry page (add grades for courses)
│   └── edit.html       → Edit existing scores
├── results/
│   └── view.html       → Official result sheet (shows GPA, CGPA, all grades)
└── gpa/
    └── view.html       → GPA summary page
```

### Static Folder (`static/`)

CSS files and images that make the website look nice:

```
static/
└── style.css           → Styling (colors, layout, spacing, fonts)
```

### Database File

```
rps.db                 → SQLite database (created automatically when app starts)
                         Stores all students, courses, scores, and results
```

---

## 🚀 Getting Started

### Step 1: Install Dependencies

Before running the app, install required packages:

```bash
cd /home/hazey/Documents/rps
~/venv/bin/pip install -r requirements.txt
```

### Step 2: Run the Application

```bash
~/venv/bin/python3 app.py
```

You should see:
```
[RPS] Database ready → /path/to/rps.db
 * Running on http://127.0.0.1:5000
```

### Step 3: Open in Browser

Go to: **http://localhost:5000**

The app will automatically redirect you to the Students page.

### Step 4: Stop the App

Press **CTRL + C** in the terminal where the app is running.

---

## 📊 Database Explained

The app uses **SQLite** (a simple file-based database). Think of it like a spreadsheet with multiple sheets:

### Table: `students`
Stores student information:
- **id** - Unique number for each student (auto-generated)
- **full_name** - Student's name
- **matric_number** - Student ID (must be unique)
- **department** - Department (e.g., Computer Science)
- **level** - Academic level (100, 200, 300, 400, 500)

### Table: `courses`
Stores course information:
- **id** - Unique course number
- **course_code** - Course identifier (e.g., CS101)
- **course_title** - Course name
- **credit_unit** - Credits earned (1-6)
- **semester** - Which semester (First or Second)
- **level** - What level takes this course (100, 200, etc.)

### Table: `scores`
Stores student grades for each course:
- **id** - Unique score record number
- **student_id** - Which student (links to `students` table)
- **course_id** - Which course (links to `courses` table)
- **ca_score** - Continuous Assessment score (0-30)
- **exam_score** - Exam score (0-70)
- **total_score** - CA + Exam (0-100) [calculated automatically]
- **grade** - Letter grade (A, B, C, D, E, F) [calculated automatically]
- **grade_point** - Grade point value (5.0, 4.0, 3.0, etc.) [calculated automatically]

### Table: `results`
Stores finalized result sheets:
- Copies of score data with **GPA** and **CGPA** calculated

---

## 🎓 Understanding GPA & CGPA

### What is GPA?
**GPA = Grade Point Average** for a semester. Formula:

```
GPA = (Sum of: Grade Point × Credit Units) / Total Credit Units
```

**Example:**
- Course A: Grade Point 5.0 × 3 Credits = 15.0
- Course B: Grade Point 4.0 × 4 Credits = 16.0
- Total: (15.0 + 16.0) / (3 + 4) = 31.0 / 7 = **4.43 GPA**

### What is CGPA?
**CGPA = Cumulative GPA** across all semesters. Calculated as:

- **1 Semester**: CGPA = GPA of that semester
- **2+ Semesters**: CGPA = weighted average of all semester GPAs

**Example (2 semesters):**
- Semester 1: GPA 4.2 with 20 credits
- Semester 2: GPA 3.8 with 18 credits
- CGPA = (4.2×20 + 3.8×18) / (20+18) = (84+68.4) / 38 = **4.01 CGPA**

### Grading Scale

| Grade | Points | Score Range |
|-------|--------|-------------|
| A     | 5.0    | 70–100      |
| B     | 4.0    | 60–69       |
| C     | 3.0    | 50–59       |
| D     | 2.0    | 45–49       |
| E     | 1.0    | 40–44       |
| F     | 0.0    | < 40        |

---

## 📝 File Descriptions in Detail

### `app.py` - The Main Application

This is the **entry point** of the entire application. It:

1. Creates the Flask app
2. Sets up the database when it first runs
3. Registers all the routes (pages) from other files
4. Starts the web server

**Key functions:**
- `init_app()` - Initializes the app configuration
- Route for `/` - redirects to student list page

👉 **Beginners**: This is like the "main" file - it's what makes everything run together.

---

### `database.py` - Database Management

Handles all database operations. Think of it as the **data storage system**.

**Key functions:**
- `get_connection()` - Opens a connection to the database
- `init_db()` - Creates all tables when the app first starts
- `populate_students()` - Adds sample student data for testing
- `populate_scores()` - Adds sample grades for testing
- `calculate_grade()` - Converts numeric scores to letter grades

**Why it's important**: All other files use functions from this file to save/retrieve data.

👉 **Beginners**: If you need to change how data is stored (add new fields, tables, etc.), this is where you do it.

---

### `students.py` - Student Management

Handles the **Students** feature. Has routes for:

- `GET /students/` - Show list of all students
- `POST /students/create` - Save a new student
- `GET /students/<id>/edit` - Show edit form for a student
- `POST /students/<id>/update` - Save changes to a student
- `GET /students/<id>/delete` - Delete a student

**Key validation:**
- Student name must not be empty
- Matric number must be unique (no duplicates)
- Level must be a valid academic level (100, 200, 300, 400, 500)

👉 **Beginners**: This shows the pattern for building CRUD features (Create, Read, Update, Delete).

---

### `courses.py` - Course Management

Handles the **Courses** feature. Has routes for:

- `GET /courses/` - Show all courses
- `POST /courses/create` - Add a new course
- `GET /courses/<id>/edit` - Show edit form
- `POST /courses/<id>/update` - Save changes

**Key fields:**
- Course code must be unique
- Credit units must be 1–6
- Semester must be "First" or "Second"
- Level must match academic levels

---

### `scores.py` - Grade Entry & Calculation

Handles entering and managing student grades. Routes:

- `GET /scores/` - Show all scores
- `POST /scores/create` - Add a new grade
- `GET /scores/<id>/edit` - Edit a grade
- `POST /scores/<id>/update` - Save grade changes

**Automatic calculations:**
- Converts CA + Exam scores to total (0-100)
- Automatically assigns letter grade based on total
- Calculates grade point value

👉 **Beginners**: The `calculate_grade()` function shows how to convert a number to a grade - good example of conditional logic.

---

### `results.py` - Result Sheet & GPA/CGPA

Generates **official result sheets** with GPA and CGPA calculations.

**Key functions:**
- `_get_student_results()` - Fetches all grades for a student
- `_get_student_results_by_semester()` - Groups grades by semester
- `_calculate_gpa()` - Calculates GPA from course results
- `_calculate_cgpa()` - Calculates CGPA using school standards

**Routes:**
- `GET /results/<student_id>` - Show official result sheet

👉 **Beginners**: This demonstrates how to do advanced calculations in Python - good learning material!

---

### `gpa.py` - GPA Helper

A reusable module for GPA calculations. Contains:

- `calculate_gpa()` - Generic GPA calculation function

**Why it exists**: Avoids repeating code - if you need GPA in multiple places, you import from here.

👉 **Beginners**: This teaches the concept of **code reusability** - don't repeat yourself!

---

### Template Files

Templates are **HTML files with Python embedded** (using Jinja2 template engine). They create the web pages.

#### `base.html`
The **master template** - included in all other pages. Contains:
- Navigation menu
- Page header/footer
- CSS styling
- Overall layout

**Why it's important**: If you want to change the look of ALL pages at once, edit this file.

#### `students/index.html`
Shows the **student list page** with:
- Table of all students
- Buttons to add, edit, delete
- Search/filter options (optional)

#### `students/edit.html`
Form for **adding/editing a student**:
- Name field
- Matric number field
- Department dropdown
- Level dropdown

#### Similar pattern for:
- `courses/index.html` & `courses/edit.html`
- `scores/index.html` & `scores/edit.html`
- `results/view.html`
- `gpa/view.html`

👉 **Beginners**: Templates mix HTML with `{{ }}` syntax for Python variables. Learn basic HTML + Jinja2 syntax to modify these.

---

## 🔧 Common Tasks for Beginners

### Task 1: Add a New Student

1. Visit **http://localhost:5000/students/**
2. Click **"Add New Student"**
3. Fill in the form
4. Click **Submit**
5. The app saves to database automatically

### Task 2: Enter Grades for a Student

1. Visit **http://localhost:5000/scores/**
2. Select student and course
3. Enter CA score (0-30) and Exam score (0-70)
4. Click **Save**
5. Total, grade, and grade point are calculated automatically

### Task 3: View a Student's Result Sheet

1. Go to **Students** page
2. Click on a student's name or **View Results**
3. See all their courses, grades, GPA, and CGPA

### Task 4: Reset the Database

To start fresh with a clean database:

```bash
rm rps.db
~/venv/bin/python3 app.py
```

The app will create a new empty database on startup.

---

## 🎯 How to Modify the Code

### Add a New Field to Students (Example)

**What you want**: Add a "Date of Birth" field to student records.

**Steps:**

1. **Edit `database.py`** - Add column to CREATE TABLE:
   ```python
   date_of_birth TEXT,
   ```

2. **Edit `templates/students/edit.html`** - Add input field:
   ```html
   <input type="date" name="date_of_birth" required>
   ```

3. **Edit `students.py`** - Update INSERT/UPDATE queries:
   ```python
   date_of_birth
   ```

4. **Delete `rps.db`** and restart app

👉 **Beginners**: This shows the full cycle: database → code → template.

---

## � Deploying to Render

Render is a simple hosting platform. Follow these steps to deploy your RPS app:

### Step 1: Prepare Your Repository

Push your code to GitHub:

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/rps.git
git push -u origin main
```

### Step 2: Create a `Procfile`

Create a file named `Procfile` (no extension) in the project root:

```
web: gunicorn app:app
```

This tells Render how to start your app using Gunicorn.

### Step 3: Update `requirements.txt`

Make sure your `requirements.txt` includes:

```
flask
gunicorn
```

Run this to generate the file:

```bash
~/venv/bin/pip freeze > requirements.txt
```

### Step 4: Create `render.yaml` (Optional but Recommended)

Create `render.yaml` in the project root for automatic deployment config:

```yaml
services:
  - type: web
    name: rps
    env: python
    plan: free
    buildCommand: pip install -r requirements.txt
    startCommand: gunicorn app:app
    envVars:
      - key: PYTHON_VERSION
        value: 3.11
```

### Step 5: Deploy on Render

1. Go to **https://render.com**
2. Sign up or log in with GitHub
3. Click **"New +"** → **"Web Service"**
4. Select your GitHub repository
5. Fill in:
   - **Name**: `rps` (or any name)
   - **Environment**: Python
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
6. Leave other settings as default
7. Click **Deploy**

### Step 6: Wait for Deployment

Render will:
1. Pull your code from GitHub
2. Install dependencies
3. Start the app with Gunicorn
4. Give you a live URL (e.g., `https://rps.render.com`)

### Step 7: Test Your App

Visit your Render URL and test all features.

---

## 🔧 Fixing Common Deployment Issues

### Issue: "ModuleNotFoundError: No module named 'flask'"

**Solution**: Make sure `requirements.txt` has Flask and Gunicorn:

```
flask
gunicorn
```

Then rebuild on Render (Settings → Trigger Deploy).

### Issue: "Address already in use"

**Solution**: Render automatically handles ports. Don't hardcode port `5000`. Change your `app.py`:

**Before:**
```python
if __name__ == "__main__":
    app.run(debug=True, port=5000)
```

**After:**
```python
if __name__ == "__main__":
    app.run()  # Use default or PORT env variable
```

### Issue: "Database is locked" or "permission denied"

**Solution**: SQLite works locally but can cause issues on shared hosting. For production, consider:

1. **Quick fix**: Use Render's disk persistence (keep SQLite)
2. **Better**: Migrate to PostgreSQL (paid tier)

For now, SQLite should work fine on the free tier.

### Issue: "Static files not loading" (CSS not showing)

**Solution**: Make sure your `static/` folder exists and Flask serves it. In `app.py`:

```python
app = Flask(__name__, static_folder='static', static_url_path='/static')
```

### Issue: "Post-deploy failed"

**Solution**: Check the deployment logs on Render:
1. Go to your service
2. Click **Logs** tab
3. Read the error message
4. Fix the issue in your code
5. Push to GitHub
6. Render auto-redeploys

---

## Why Gunicorn?

- **Production-ready**: Flask's built-in server is only for development
- **Multi-worker**: Can handle multiple requests at once
- **Lean**: Lightweight and reliable
- **Render-compatible**: Works perfectly with Render's infrastructure
- **Free**: Open source

**Gunicorn command breakdown:**
```
gunicorn app:app
         ↑   ↑
      module app name (Flask instance in app.py)
```

---

## �🔒 Security Notes

This app is **educational only**, not production-ready. Before deploying:

- [ ] Use environment variables for secret keys
- [ ] Disable debug mode
- [ ] Add input validation for all forms
- [ ] Use HTTPS instead of HTTP
- [ ] Add user authentication (login system)
- [ ] Add logging for debugging

---

## 📚 Learning Resources

To understand this project better, learn:

1. **Python Basics** - variables, functions, loops, conditionals
2. **Flask** - blueprints, routes, templates
3. **SQLite** - basic SQL queries, foreign keys
4. **HTML/CSS** - form creation, styling
5. **Jinja2** - template syntax for embedding Python in HTML

---

## ❓ FAQ for Beginners

**Q: What does "Blueprint" mean?**
A: A blueprint is a module that groups related routes (pages). Like having a "students" blueprint that handles all student-related pages.

**Q: Why use a database instead of saving to a file?**
A: Databases are designed for fast searching, filtering, and complex queries. Much better for larger applications.

**Q: What's the difference between `GET` and `POST` routes?**
A: `GET` is for viewing pages. `POST` is for submitting data (forms). Simple rule: viewing = GET, saving = POST.

**Q: Can I run this on Windows/Mac?**
A: Yes! Just use your system's Python virtual environment instead of `~/venv/bin/python3`.

**Q: What if I see an error?**
A: Read the error message carefully. It usually tells you exactly what's wrong. Use `print()` statements in Python to debug.

---

## 📞 Support

Questions? Look at:
1. The **comments in the code** - they explain what each section does
2. The **docstrings in functions** - start with `"""` and describe what the function does
3. This **README** - you're reading it!
4. **Flask official documentation** - https://flask.palletsprojects.com/

---

**Happy Learning! 🎉**
