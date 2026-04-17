import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "rps.db")


def get_connection() -> sqlite3.Connection:
    """Return a new SQLite connection with row_factory set."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    """Create all tables if they do not already exist."""
    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS students (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name     TEXT    NOT NULL,
                matric_number TEXT    NOT NULL UNIQUE,
                department    TEXT    NOT NULL,
                level         TEXT    NOT NULL
            );

            CREATE TABLE IF NOT EXISTS courses (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                course_code  TEXT    NOT NULL UNIQUE,
                course_title TEXT    NOT NULL,
                credit_unit  INTEGER NOT NULL CHECK(credit_unit BETWEEN 1 AND 6),
                semester     TEXT    NOT NULL CHECK(semester IN ('First','Second')),
                level        TEXT    NOT NULL CHECK(level IN ('100','200','300','400','500'))
            );

            CREATE TABLE IF NOT EXISTS scores (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id   INTEGER NOT NULL,
                course_id    INTEGER NOT NULL,
                ca_score     INTEGER NOT NULL CHECK(ca_score BETWEEN 0 AND 30),
                exam_score   INTEGER NOT NULL CHECK(exam_score BETWEEN 0 AND 70),
                total_score  INTEGER NOT NULL,
                grade        TEXT    NOT NULL,
                grade_point  REAL    NOT NULL,
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
                FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
                UNIQUE(student_id, course_id)
            );

            CREATE TABLE IF NOT EXISTS results (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id      INTEGER NOT NULL,
                course_id       INTEGER NOT NULL,
                ca_score        INTEGER NOT NULL,
                exam_score      INTEGER NOT NULL,
                total_score     INTEGER NOT NULL,
                grade           TEXT    NOT NULL,
                grade_point     REAL    NOT NULL,
                gpa             REAL,
                cgpa            REAL,
                date_generated  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
                FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
            );
        """)
    print(f"[RPS] Database ready → {DB_PATH}")

def populate_students() -> None:
    """Helper function to populate the students table with sample data."""
    sample_students = [
        ("Chioma Okafor", "20255771", "Computer Science", "200"),
        ("Adeyemi Oluwaseun", "20255772", "Information Technology", "300"),
        ("Zainab Muhammad", "20255773", "Software Engineering", "100"),
        ("Kunle Adeleke", "20255774", "Computer Science", "400"),
        ("Ngozi Eze", "20255775", "Information Technology", "200"),
        ("Tunde Ajayi", "20255776", "Cybersecurity", "300"),
        ("Amara Okonkwo", "20255777", "Computer Science", "100"),
        ("Ibrahim Hassan", "20255778", "Data Science", "400"),
        ("Blessing Nwosu", "20255779", "Software Engineering", "200"),
        ("Chinedu Mba", "20255780", "Information Technology", "500"),
        ("Fatima Usman", "20255781", "Computer Science", "300"),
        ("Emeka Igbokwe", "20255782", "Cybersecurity", "100"),
        ("Aisha Abdullahi", "20255783", "Software Engineering", "400"),
        ("Victor Okocha", "20255784", "Data Science", "200"),
        ("Nneka Obi", "20255785", "Information Technology", "100"),
        ("Segun Adebayo", "20255786", "Computer Science", "500"),
        ("Oluwatoyin Olumide", "20255787", "Software Engineering", "300"),
        ("Musa Abdulrahman", "20255788", "Cybersecurity", "200"),
        ("Ifeoma Anyanwu", "20255789", "Data Science", "300"),
        ("Uche Nwankwo", "20255790", "Information Technology", "400"),
    ]

    with get_connection() as conn:
        for full_name, matric_number, department, level in sample_students:
            try:
                conn.execute(
                    """INSERT INTO students (full_name, matric_number, department, level)
                       VALUES (?, ?, ?, ?)""",
                    (full_name, matric_number, department, level),
                )
            except sqlite3.IntegrityError:
                # Student already exists, skip
                pass
        conn.commit()
    print("[RPS] Sample students populated.")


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

def populate_scores() -> None:
    """Populate scores table with realistic data based on student levels."""
    
    # Score ranges by student level
    score_ranges = {
        "200": {"ca": (15, 29), "exam": (38, 70)},
        "300": {"ca": (18, 29), "exam": (41, 70)},
        "400": {"ca": (20, 29), "exam": (45, 70)},
        "500": {"ca": (22, 29), "exam": (48, 70)},
    }
    
    # Predefined score data for consistent testing
    score_data = {
        # Student ID 1 - Chioma Okafor (200L)
        1: [(27, 62), (25, 59), (28, 65), (22, 55), (26, 61), (24, 58), (23, 56), (27, 63), (25, 60), (24, 59), (26, 62)],
        # Student ID 2 - Adeyemi Oluwaseun (300L)
        2: [(29, 67), (27, 64), (28, 66), (23, 57), (26, 63), (24, 60), (25, 61), (27, 65), (26, 62), (25, 61), (26, 63)],
        # Student ID 4 - Kunle Adeleke (400L)
        4: [(28, 67), (26, 64), (29, 69), (24, 60), (27, 66), (25, 62), (26, 63), (28, 68), (27, 65), (26, 64), (27, 66)],
        # Student ID 5 - Ngozi Eze (200L)
        5: [(24, 58), (22, 55), (25, 60), (18, 48), (23, 57), (21, 54), (20, 52), (23, 58), (22, 56), (21, 55), (24, 59)],
        # Student ID 6 - Tunde Ajayi (300L)
        6: [(22, 54), (20, 51), (23, 55), (19, 49), (21, 53), (20, 51), (19, 49), (22, 54), (21, 52), (20, 51), (22, 55)],
        # Student ID 8 - Ibrahim Hassan (400L)
        8: [(23, 56), (21, 53), (24, 57), (20, 51), (22, 55), (21, 53), (22, 54), (23, 56), (22, 55), (21, 53), (23, 57)],
        # Student ID 9 - Blessing Nwosu (200L)
        9: [(20, 50), (19, 48), (21, 52), (16, 42), (20, 50), (18, 46), (17, 44), (19, 49), (20, 51), (18, 48), (21, 53)],
        # Student ID 10 - Chinedu Mba (500L)
        10: [(26, 62), (24, 59), (27, 64), (22, 55), (25, 61), (23, 58), (24, 59), (26, 63), (25, 61), (24, 59), (25, 62)],
        # Student ID 11 - Fatima Usman (300L)
        11: [(19, 48), (18, 46), (20, 50), (17, 43), (18, 47), (17, 44), (16, 41), (19, 48), (18, 46), (17, 44), (20, 51)],
        # Student ID 13 - Aisha Abdullahi (400L)
        13: [(20, 51), (18, 47), (21, 53), (17, 44), (19, 49), (18, 47), (17, 45), (20, 51), (19, 49), (18, 47), (20, 52)],
        # Student ID 14 - Victor Okocha (200L)
        14: [(26, 61), (23, 57), (27, 63), (24, 60), (25, 61), (22, 56), (25, 62), (26, 64), (24, 59), (23, 58), (25, 61)],
        # Student ID 17 - Oluwatoyin Olumide (300L)
        17: [(25, 59), (23, 56), (26, 61), (21, 53), (24, 59), (22, 55), (23, 57), (25, 60), (24, 58), (22, 56), (25, 61)],
        # Student ID 18 - Musa Abdulrahman (200L)
        18: [(18, 45), (17, 43), (19, 47), (15, 38), (18, 44), (16, 41), (15, 39), (17, 43), (18, 45), (16, 42), (19, 48)],
        # Student ID 19 - Ifeoma Anyanwu (300L)
        19: [(21, 52), (20, 50), (22, 54), (18, 46), (20, 51), (19, 49), (20, 50), (21, 52), (20, 51), (19, 49), (21, 52)],
        # Student ID 20 - Uche Nwankwo (400L)
        20: [(24, 58), (22, 55), (25, 60), (21, 52), (23, 57), (21, 53), (22, 55), (24, 59), (23, 57), (22, 54), (24, 60)],
    }

    with get_connection() as conn:
        # Get students and courses
        students = conn.execute("SELECT id, level FROM students").fetchall()
        courses = conn.execute("SELECT id FROM courses ORDER BY id").fetchall()

        for student in students:
            student_id = student["id"]
            student_level = student["level"]

            # Only 200L and above can take 200L courses
            if student_level in ["100"]:
                continue

            # Get scores for this student if available
            if student_id in score_data:
                scores = score_data[student_id]
            else:
                # Generate random scores if not in predefined data
                ca_min, ca_max = score_ranges.get(student_level, (15, 29))["ca"]
                exam_min, exam_max = score_ranges.get(student_level, (38, 70))["exam"]
                scores = [(ca_min, exam_min)] * 11  # Placeholder

            # Insert scores for each course
            for i, course in enumerate(courses):
                if i < len(scores):
                    ca_score, exam_score = scores[i]
                    total_score = ca_score + exam_score
                    grade, grade_point = calculate_grade(total_score)

                    try:
                        conn.execute(
                            """INSERT INTO scores 
                               (student_id, course_id, ca_score, exam_score, total_score, grade, grade_point)
                               VALUES (?, ?, ?, ?, ?, ?, ?)""",
                            (student_id, course["id"], ca_score, exam_score, total_score, grade, grade_point),
                        )
                    except sqlite3.IntegrityError:
                        pass

        conn.commit()
    print("[RPS] Sample scores populated.") 

def depopulate_results() -> None:
    """Remove all populated data (results)."""
    with get_connection() as conn:
        conn.execute("DELETE FROM results")
        conn.commit()
    print("[RPS] All data depopulated.")