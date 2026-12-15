"""
E-Learn: E-Learning and Online Examination Management System
Flask backend powered by Python's built-in sqlite3 module.
"""

import os
import sqlite3
from flask import Flask, flash, jsonify, redirect, render_template, request, url_for

from db_connection import get_db_connection, init_db

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "elearn-sqlite-practical-secret")
app.config["DEBUG"] = os.environ.get("FLASK_DEBUG", "false").strip().lower() in (
    "1",
    "true",
    "yes",
)

# Initialize database with schema, view, and sample data only when newly created
init_db(reset=False)


# ---------------------------------------------------------------------------
# SQL Reports Registry (10 Required Queries + DENSE_RANK() Bonus)
# ---------------------------------------------------------------------------
REPORTS = [
    {
        "id": "1",
        "number": "Report 1",
        "title": "Students Enrolled in a Given Course (Sorted by Name)",
        "concepts": "WHERE, JOIN, ORDER BY",
        "explanation": (
            "Joins Student and Enrollment on student_id, filters rows by the selected "
            "course_id using a parameterized WHERE clause, and sorts alphabetically with ORDER BY."
        ),
        "needs_course_param": True,
        "sql": (
            "SELECT s.student_id, s.name, s.email, s.dept\n"
            "FROM Student s\n"
            "JOIN Enrollment e ON s.student_id = e.student_id\n"
            "WHERE e.course_id = ?\n"
            "ORDER BY s.name ASC;"
        ),
    },
    {
        "id": "2",
        "number": "Report 2",
        "title": "Number of Students Enrolled per Course",
        "concepts": "LEFT JOIN, GROUP BY, COUNT()",
        "explanation": (
            "Uses LEFT JOIN so courses with zero enrollments still appear, then groups by "
            "course_id and title to count enrolled students with COUNT(e.student_id)."
        ),
        "needs_course_param": False,
        "sql": (
            "SELECT c.course_id, c.title,\n"
            "       COUNT(e.student_id) AS total_students\n"
            "FROM Course c\n"
            "LEFT JOIN Enrollment e ON c.course_id = e.course_id\n"
            "GROUP BY c.course_id, c.title;"
        ),
    },
    {
        "id": "3",
        "number": "Report 3",
        "title": "Average Marks per Course",
        "concepts": "JOIN, AVG(), GROUP BY",
        "explanation": (
            "Joins Course with ExamResult and computes the arithmetic mean of marks for "
            "each course using the AVG() aggregate function and GROUP BY."
        ),
        "needs_course_param": False,
        "sql": (
            "SELECT c.course_id, c.title,\n"
            "       AVG(er.marks) AS average_marks\n"
            "FROM Course c\n"
            "JOIN ExamResult er ON c.course_id = er.course_id\n"
            "GROUP BY c.course_id, c.title;"
        ),
    },
    {
        "id": "4",
        "number": "Report 4",
        "title": "Courses with Average Marks Above 60",
        "concepts": "HAVING, GROUP BY, AVG()",
        "explanation": (
            "Filters grouped aggregate results using HAVING AVG(er.marks) > 60. Unlike WHERE, "
            "HAVING filters groups after aggregation."
        ),
        "needs_course_param": False,
        "sql": (
            "SELECT c.course_id, c.title,\n"
            "       AVG(er.marks) AS average_marks\n"
            "FROM Course c\n"
            "JOIN ExamResult er ON c.course_id = er.course_id\n"
            "GROUP BY c.course_id, c.title\n"
            "HAVING AVG(er.marks) > 60;"
        ),
    },
    {
        "id": "5",
        "number": "Report 5",
        "title": "Student + Course + Marks Report",
        "concepts": "INNER JOIN",
        "explanation": (
            "Combines three tables (Student, ExamResult, Course) via INNER JOIN to display "
            "each student's marks alongside the corresponding course title."
        ),
        "needs_course_param": False,
        "sql": (
            "SELECT s.student_id, s.name,\n"
            "       c.title, er.marks\n"
            "FROM Student s\n"
            "JOIN ExamResult er ON s.student_id = er.student_id\n"
            "JOIN Course c ON er.course_id = c.course_id;"
        ),
    },
    {
        "id": "6",
        "number": "Report 6",
        "title": "Students Not Enrolled in Any Course",
        "concepts": "LEFT JOIN, IS NULL",
        "explanation": (
            "Performs a LEFT JOIN from Student to Enrollment and checks WHERE e.student_id IS NULL "
            "to find unmatched student records with zero enrollments."
        ),
        "needs_course_param": False,
        "sql": (
            "SELECT s.student_id, s.name, s.email, s.dept\n"
            "FROM Student s\n"
            "LEFT JOIN Enrollment e ON s.student_id = e.student_id\n"
            "WHERE e.student_id IS NULL;"
        ),
    },
    {
        "id": "7",
        "number": "Report 7",
        "title": "Topper of Each Course (Including Ties)",
        "concepts": "Subquery, MAX()",
        "explanation": (
            "Uses a correlated subquery with MAX(er2.marks) for each course so every student "
            "matching the highest mark in their course—including ties—is returned."
        ),
        "needs_course_param": False,
        "sql": (
            "SELECT c.title, s.name, er.marks\n"
            "FROM ExamResult er\n"
            "JOIN Student s ON er.student_id = s.student_id\n"
            "JOIN Course c ON er.course_id = c.course_id\n"
            "WHERE er.marks = (\n"
            "    SELECT MAX(er2.marks)\n"
            "    FROM ExamResult er2\n"
            "    WHERE er2.course_id = er.course_id\n"
            ");"
        ),
    },
    {
        "id": "8",
        "number": "Report 8",
        "title": "Students Scoring Above Their Course Average",
        "concepts": "Correlated Subquery",
        "explanation": (
            "For each ExamResult row, the inner correlated subquery calculates the average marks "
            "for that specific course_id, keeping only students strictly above average."
        ),
        "needs_course_param": False,
        "sql": (
            "SELECT s.name, c.title, er.marks\n"
            "FROM ExamResult er\n"
            "JOIN Student s ON er.student_id = s.student_id\n"
            "JOIN Course c ON er.course_id = c.course_id\n"
            "WHERE er.marks > (\n"
            "    SELECT AVG(er2.marks)\n"
            "    FROM ExamResult er2\n"
            "    WHERE er2.course_id = er.course_id\n"
            ");"
        ),
    },
    {
        "id": "9",
        "number": "Report 9",
        "title": "Students Who Completed a Course",
        "concepts": "JOIN, WHERE Status Filtering",
        "explanation": (
            "Joins Student, Enrollment, and Course and filters records with "
            "WHERE e.status = 'Completed' to list all completed course enrollments."
        ),
        "needs_course_param": False,
        "sql": (
            "SELECT s.student_id, s.name,\n"
            "       c.title, e.enroll_date, e.status\n"
            "FROM Student s\n"
            "JOIN Enrollment e ON s.student_id = e.student_id\n"
            "JOIN Course c ON e.course_id = c.course_id\n"
            "WHERE e.status = 'Completed';"
        ),
    },
    {
        "id": "10",
        "number": "Report 10",
        "title": "Student Performance View (vw_student_performance)",
        "concepts": "CREATE VIEW, LEFT JOIN",
        "explanation": (
            "Creates and queries the database VIEW vw_student_performance, combining Student, "
            "Enrollment, Course, and optional ExamResult (NULL if not yet examined)."
        ),
        "needs_course_param": False,
        "view_ddl": (
            "CREATE VIEW vw_student_performance AS\n"
            "SELECT\n"
            "    s.student_id,\n"
            "    s.name AS student_name,\n"
            "    s.dept,\n"
            "    c.course_id,\n"
            "    c.title AS course_title,\n"
            "    er.marks,\n"
            "    e.status\n"
            "FROM Student s\n"
            "JOIN Enrollment e ON s.student_id = e.student_id\n"
            "JOIN Course c ON e.course_id = c.course_id\n"
            "LEFT JOIN ExamResult er\n"
            "    ON e.student_id = er.student_id\n"
            "    AND e.course_id = er.course_id;"
        ),
        "sql": "SELECT * FROM vw_student_performance;",
    },
    {
        "id": "bonus",
        "number": "Bonus Report",
        "title": "DENSE_RANK() Students by Marks Within Each Course",
        "concepts": "Window Function (DENSE_RANK, PARTITION BY)",
        "explanation": (
            "Uses the DENSE_RANK() window function partitioned by er.course_id and ordered by "
            "er.marks DESC. Tied marks receive the same rank without skipping subsequent rank numbers."
        ),
        "needs_course_param": False,
        "sql": (
            "SELECT\n"
            "    c.title,\n"
            "    s.name,\n"
            "    er.marks,\n"
            "    DENSE_RANK() OVER (\n"
            "        PARTITION BY er.course_id\n"
            "        ORDER BY er.marks DESC\n"
            "    ) AS course_rank\n"
            "FROM ExamResult er\n"
            "JOIN Student s ON er.student_id = s.student_id\n"
            "JOIN Course c ON er.course_id = c.course_id;"
        ),
    },
]

REPORTS_BY_ID = {r["id"]: r for r in REPORTS}


def _format_cell(value):
    """Format numeric floats cleanly while preserving None as NULL."""
    if isinstance(value, float):
        return round(value, 2)
    return value


def _friendly_integrity_error(err_msg, context=""):
    """Translate sqlite3.IntegrityError messages into clear explanations."""
    msg = str(err_msg)
    if "UNIQUE constraint failed: Student.email" in msg:
        return "A student with this email address already exists (UNIQUE constraint)."
    if "UNIQUE constraint failed: Enrollment.student_id, Enrollment.course_id" in msg or (
        "PRIMARY KEY" in msg and context == "enrollment"
    ):
        return (
            "This student is already enrolled in the selected course "
            "(Composite Primary Key constraint on (student_id, course_id))."
        )
    if "UNIQUE constraint failed: ExamResult.student_id, ExamResult.course_id" in msg:
        return (
            "An examination result already exists for this student and course "
            "(UNIQUE constraint on (student_id, course_id))."
        )
    if "CHECK constraint failed" in msg:
        if "marks" in msg or context == "exam":
            return "Marks must be between 0 and 100 (CHECK constraint failed)."
        if "duration_weeks" in msg or context == "course":
            return "Duration in weeks must be greater than 0 (CHECK constraint failed)."
        if "status" in msg or context == "enrollment":
            return "Status must be 'Active', 'Completed', or 'Dropped' (CHECK constraint failed)."
        return f"CHECK constraint failed: {msg}"
    if "FOREIGN KEY constraint failed" in msg:
        if context == "exam":
            return (
                "Cannot save examination marks: the student is not enrolled in the selected course "
                "(FOREIGN KEY constraint referencing Enrollment(student_id, course_id))."
            )
        return "Foreign key constraint failed: referenced student or course does not exist."
    return f"Database integrity error: {msg}"


# ---------------------------------------------------------------------------
# PAGE 1: DASHBOARD
# ---------------------------------------------------------------------------
@app.route("/")
def dashboard():
    conn = get_db_connection()
    try:
        stats = {
            "total_students": conn.execute("SELECT COUNT(*) FROM Student;").fetchone()[0],
            "total_courses": conn.execute("SELECT COUNT(*) FROM Course;").fetchone()[0],
            "total_enrollments": conn.execute("SELECT COUNT(*) FROM Enrollment;").fetchone()[0],
            "total_results": conn.execute("SELECT COUNT(*) FROM ExamResult;").fetchone()[0],
            "average_marks": conn.execute(
                "SELECT COALESCE(ROUND(AVG(marks), 2), 0) FROM ExamResult;"
            ).fetchone()[0],
            "completed_enrollments": conn.execute(
                "SELECT COUNT(*) FROM Enrollment WHERE status = 'Completed';"
            ).fetchone()[0],
        }

        enroll_per_course = conn.execute(
            """
            SELECT c.title, COUNT(e.student_id) AS total_students
            FROM Course c
            LEFT JOIN Enrollment e ON c.course_id = e.course_id
            GROUP BY c.course_id, c.title
            ORDER BY c.course_id ASC;
            """
        ).fetchall()

        avg_marks_per_course = conn.execute(
            """
            SELECT c.title, ROUND(AVG(er.marks), 2) AS average_marks
            FROM Course c
            JOIN ExamResult er ON c.course_id = er.course_id
            GROUP BY c.course_id, c.title
            ORDER BY c.course_id ASC;
            """
        ).fetchall()

        status_dist = conn.execute(
            """
            SELECT status, COUNT(*) AS total
            FROM Enrollment
            GROUP BY status
            ORDER BY status ASC;
            """
        ).fetchall()
    finally:
        conn.close()

    chart_data = {
        "enroll_labels": [row["title"] for row in enroll_per_course],
        "enroll_values": [row["total_students"] for row in enroll_per_course],
        "avg_labels": [row["title"] for row in avg_marks_per_course],
        "avg_values": [row["average_marks"] for row in avg_marks_per_course],
        "status_labels": [row["status"] for row in status_dist],
        "status_values": [row["total"] for row in status_dist],
    }

    return render_template("dashboard.html", stats=stats, chart_data=chart_data)


# ---------------------------------------------------------------------------
# PAGE 2: STUDENT MANAGEMENT
# ---------------------------------------------------------------------------
@app.route("/students")
def students():
    search_query = request.args.get("q", "").strip()
    conn = get_db_connection()
    try:
        if search_query:
            pattern = f"%{search_query}%"
            rows = conn.execute(
                """
                SELECT student_id, name, email, dept
                FROM Student
                WHERE name LIKE ?
                   OR email LIKE ?
                   OR dept LIKE ?
                   OR CAST(student_id AS TEXT) LIKE ?
                ORDER BY student_id ASC;
                """,
                (pattern, pattern, pattern, pattern),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT student_id, name, email, dept FROM Student ORDER BY student_id ASC;"
            ).fetchall()
    finally:
        conn.close()

    return render_template("students.html", students=rows, search_query=search_query)


@app.route("/students/add", methods=["POST"])
def add_student():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    dept = request.form.get("dept", "").strip()

    if not name or not email or not dept:
        flash("All student fields (Name, Email, Department) are required.", "error")
        return redirect(url_for("students"))

    conn = get_db_connection()
    try:
        conn.execute(
            "INSERT INTO Student (name, email, dept) VALUES (?, ?, ?);",
            (name, email, dept),
        )
        conn.commit()
        flash(f"Student '{name}' added successfully.", "success")
    except sqlite3.IntegrityError as exc:
        flash(_friendly_integrity_error(exc, "student"), "error")
    finally:
        conn.close()
    return redirect(url_for("students"))


@app.route("/students/update/<int:student_id>", methods=["POST"])
def update_student(student_id):
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    dept = request.form.get("dept", "").strip()

    if not name or not email or not dept:
        flash("All student fields (Name, Email, Department) are required.", "error")
        return redirect(url_for("students"))

    conn = get_db_connection()
    try:
        cur = conn.execute(
            "UPDATE Student SET name = ?, email = ?, dept = ? WHERE student_id = ?;",
            (name, email, dept, student_id),
        )
        conn.commit()
        if cur.rowcount == 0:
            flash("Student not found.", "error")
        else:
            flash(f"Student #{student_id} updated successfully.", "success")
    except sqlite3.IntegrityError as exc:
        flash(_friendly_integrity_error(exc, "student"), "error")
    finally:
        conn.close()
    return redirect(url_for("students"))


@app.route("/students/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    conn = get_db_connection()
    try:
        cur = conn.execute("DELETE FROM Student WHERE student_id = ?;", (student_id,))
        conn.commit()
        if cur.rowcount == 0:
            flash("Student not found.", "error")
        else:
            flash(
                f"Student #{student_id} deleted (cascaded related enrollments and exam results).",
                "success",
            )
    except sqlite3.Error as exc:
        flash(f"Error deleting student: {exc}", "error")
    finally:
        conn.close()
    return redirect(url_for("students"))


# ---------------------------------------------------------------------------
# PAGE 3: COURSE MANAGEMENT
# ---------------------------------------------------------------------------
@app.route("/courses")
def courses():
    search_query = request.args.get("q", "").strip()
    conn = get_db_connection()
    try:
        if search_query:
            pattern = f"%{search_query}%"
            rows = conn.execute(
                """
                SELECT course_id, title, instructor_name, duration_weeks
                FROM Course
                WHERE title LIKE ?
                   OR instructor_name LIKE ?
                   OR CAST(course_id AS TEXT) LIKE ?
                ORDER BY course_id ASC;
                """,
                (pattern, pattern, pattern),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT course_id, title, instructor_name, duration_weeks FROM Course ORDER BY course_id ASC;"
            ).fetchall()
    finally:
        conn.close()

    return render_template("courses.html", courses=rows, search_query=search_query)


@app.route("/courses/add", methods=["POST"])
def add_course():
    title = request.form.get("title", "").strip()
    instructor_name = request.form.get("instructor_name", "").strip()
    duration_raw = request.form.get("duration_weeks", "").strip()

    if not title or not instructor_name or not duration_raw:
        flash("All course fields (Title, Instructor, Duration) are required.", "error")
        return redirect(url_for("courses"))

    try:
        duration_weeks = int(duration_raw)
    except ValueError:
        flash("Duration (weeks) must be a valid integer.", "error")
        return redirect(url_for("courses"))

    conn = get_db_connection()
    try:
        conn.execute(
            "INSERT INTO Course (title, instructor_name, duration_weeks) VALUES (?, ?, ?);",
            (title, instructor_name, duration_weeks),
        )
        conn.commit()
        flash(f"Course '{title}' added successfully.", "success")
    except sqlite3.IntegrityError as exc:
        flash(_friendly_integrity_error(exc, "course"), "error")
    finally:
        conn.close()
    return redirect(url_for("courses"))


@app.route("/courses/update/<int:course_id>", methods=["POST"])
def update_course(course_id):
    title = request.form.get("title", "").strip()
    instructor_name = request.form.get("instructor_name", "").strip()
    duration_raw = request.form.get("duration_weeks", "").strip()

    if not title or not instructor_name or not duration_raw:
        flash("All course fields (Title, Instructor, Duration) are required.", "error")
        return redirect(url_for("courses"))

    try:
        duration_weeks = int(duration_raw)
    except ValueError:
        flash("Duration (weeks) must be a valid integer.", "error")
        return redirect(url_for("courses"))

    conn = get_db_connection()
    try:
        cur = conn.execute(
            """
            UPDATE Course
            SET title = ?, instructor_name = ?, duration_weeks = ?
            WHERE course_id = ?;
            """,
            (title, instructor_name, duration_weeks, course_id),
        )
        conn.commit()
        if cur.rowcount == 0:
            flash("Course not found.", "error")
        else:
            flash(f"Course #{course_id} updated successfully.", "success")
    except sqlite3.IntegrityError as exc:
        flash(_friendly_integrity_error(exc, "course"), "error")
    finally:
        conn.close()
    return redirect(url_for("courses"))


@app.route("/courses/delete/<int:course_id>", methods=["POST"])
def delete_course(course_id):
    conn = get_db_connection()
    try:
        cur = conn.execute("DELETE FROM Course WHERE course_id = ?;", (course_id,))
        conn.commit()
        if cur.rowcount == 0:
            flash("Course not found.", "error")
        else:
            flash(
                f"Course #{course_id} deleted (cascaded related enrollments and exam results).",
                "success",
            )
    except sqlite3.Error as exc:
        flash(f"Error deleting course: {exc}", "error")
    finally:
        conn.close()
    return redirect(url_for("courses"))


# ---------------------------------------------------------------------------
# PAGE 4: ENROLLMENT MANAGEMENT
# ---------------------------------------------------------------------------
@app.route("/enrollments")
def enrollments():
    conn = get_db_connection()
    try:
        student_list = conn.execute(
            "SELECT student_id, name, dept FROM Student ORDER BY name ASC;"
        ).fetchall()
        course_list = conn.execute(
            "SELECT course_id, title FROM Course ORDER BY title ASC;"
        ).fetchall()
        enrollment_rows = conn.execute(
            """
            SELECT e.student_id, s.name AS student_name, s.dept,
                   e.course_id, c.title AS course_title,
                   e.enroll_date, e.status
            FROM Enrollment e
            JOIN Student s ON e.student_id = s.student_id
            JOIN Course c ON e.course_id = c.course_id
            ORDER BY e.enroll_date DESC, s.name ASC;
            """
        ).fetchall()
    finally:
        conn.close()

    return render_template(
        "enrollments.html",
        students=student_list,
        courses=course_list,
        enrollments=enrollment_rows,
    )


@app.route("/enrollments/add", methods=["POST"])
def add_enrollment():
    student_id = request.form.get("student_id", "").strip()
    course_id = request.form.get("course_id", "").strip()
    enroll_date = request.form.get("enroll_date", "").strip()
    status = request.form.get("status", "").strip()

    if not student_id or not course_id or not enroll_date or not status:
        flash("Student, Course, Enrollment Date, and Status are all required.", "error")
        return redirect(url_for("enrollments"))

    conn = get_db_connection()
    try:
        conn.execute(
            """
            INSERT INTO Enrollment (student_id, course_id, enroll_date, status)
            VALUES (?, ?, ?, ?);
            """,
            (int(student_id), int(course_id), enroll_date, status),
        )
        conn.commit()
        flash("Student enrolled in course successfully.", "success")
    except ValueError:
        flash("Invalid Student or Course selection.", "error")
    except sqlite3.IntegrityError as exc:
        flash(_friendly_integrity_error(exc, "enrollment"), "error")
    finally:
        conn.close()
    return redirect(url_for("enrollments"))


@app.route("/enrollments/update", methods=["POST"])
def update_enrollment():
    student_id = request.form.get("student_id", "").strip()
    course_id = request.form.get("course_id", "").strip()
    status = request.form.get("status", "").strip()

    if not student_id or not course_id or not status:
        flash("Missing enrollment keys or status.", "error")
        return redirect(url_for("enrollments"))

    conn = get_db_connection()
    try:
        cur = conn.execute(
            """
            UPDATE Enrollment
            SET status = ?
            WHERE student_id = ? AND course_id = ?;
            """,
            (status, int(student_id), int(course_id)),
        )
        conn.commit()
        if cur.rowcount == 0:
            flash("Enrollment record not found.", "error")
        else:
            flash("Enrollment status updated successfully.", "success")
    except ValueError:
        flash("Invalid Student or Course ID.", "error")
    except sqlite3.IntegrityError as exc:
        flash(_friendly_integrity_error(exc, "enrollment"), "error")
    finally:
        conn.close()
    return redirect(url_for("enrollments"))


@app.route("/enrollments/delete", methods=["POST"])
def delete_enrollment():
    student_id = request.form.get("student_id", "").strip()
    course_id = request.form.get("course_id", "").strip()

    conn = get_db_connection()
    try:
        cur = conn.execute(
            "DELETE FROM Enrollment WHERE student_id = ? AND course_id = ?;",
            (int(student_id), int(course_id)),
        )
        conn.commit()
        if cur.rowcount == 0:
            flash("Enrollment record not found.", "error")
        else:
            flash("Enrollment deleted (cascaded any associated exam result).", "success")
    except (ValueError, sqlite3.Error) as exc:
        flash(f"Error deleting enrollment: {exc}", "error")
    finally:
        conn.close()
    return redirect(url_for("enrollments"))


# ---------------------------------------------------------------------------
# PAGE 5: EXAMINATION MANAGEMENT
# ---------------------------------------------------------------------------
@app.route("/examinations")
def examinations():
    conn = get_db_connection()
    try:
        student_list = conn.execute(
            "SELECT student_id, name, dept FROM Student ORDER BY name ASC;"
        ).fetchall()
        course_list = conn.execute(
            "SELECT course_id, title FROM Course ORDER BY title ASC;"
        ).fetchall()
        enrolled_pairs = conn.execute(
            """
            SELECT e.student_id, e.course_id, c.title AS course_title, e.status
            FROM Enrollment e
            JOIN Course c ON e.course_id = c.course_id
            ORDER BY c.title ASC;
            """
        ).fetchall()
        results = conn.execute(
            """
            SELECT er.result_id, er.student_id, s.name AS student_name,
                   er.course_id, c.title AS course_title,
                   er.marks, e.status AS enrollment_status
            FROM ExamResult er
            JOIN Student s ON er.student_id = s.student_id
            JOIN Course c ON er.course_id = c.course_id
            JOIN Enrollment e
                ON er.student_id = e.student_id AND er.course_id = e.course_id
            ORDER BY er.result_id DESC;
            """
        ).fetchall()
    finally:
        conn.close()

    enrolled_map = {}
    for row in enrolled_pairs:
        sid = str(row["student_id"])
        enrolled_map.setdefault(sid, []).append(
            {
                "course_id": row["course_id"],
                "course_title": row["course_title"],
                "status": row["status"],
            }
        )

    return render_template(
        "examinations.html",
        students=student_list,
        courses=course_list,
        enrolled_map=enrolled_map,
        results=results,
    )


@app.route("/examinations/add", methods=["POST"])
def add_exam_result():
    student_id = request.form.get("student_id", "").strip()
    course_id = request.form.get("course_id", "").strip()
    marks_raw = request.form.get("marks", "").strip()

    if not student_id or not course_id or not marks_raw:
        flash("Student, Course, and Marks are all required.", "error")
        return redirect(url_for("examinations"))

    try:
        sid = int(student_id)
        cid = int(course_id)
        marks = float(marks_raw)
    except ValueError:
        flash("Marks must be a valid number between 0 and 100.", "error")
        return redirect(url_for("examinations"))

    if marks < 0 or marks > 100:
        flash("Marks must be between 0 and 100 (CHECK constraint).", "error")
        return redirect(url_for("examinations"))

    conn = get_db_connection()
    try:
        conn.execute(
            "INSERT INTO ExamResult (student_id, course_id, marks) VALUES (?, ?, ?);",
            (sid, cid, round(marks, 2)),
        )
        conn.commit()
        flash("Examination marks saved successfully.", "success")
    except sqlite3.IntegrityError as exc:
        flash(_friendly_integrity_error(exc, "exam"), "error")
    finally:
        conn.close()
    return redirect(url_for("examinations"))


@app.route("/examinations/update/<int:result_id>", methods=["POST"])
def update_exam_result(result_id):
    marks_raw = request.form.get("marks", "").strip()
    try:
        marks = float(marks_raw)
    except ValueError:
        flash("Marks must be a valid number between 0 and 100.", "error")
        return redirect(url_for("examinations"))

    if marks < 0 or marks > 100:
        flash("Marks must be between 0 and 100 (CHECK constraint).", "error")
        return redirect(url_for("examinations"))

    conn = get_db_connection()
    try:
        cur = conn.execute(
            "UPDATE ExamResult SET marks = ? WHERE result_id = ?;",
            (round(marks, 2), result_id),
        )
        conn.commit()
        if cur.rowcount == 0:
            flash("Exam result not found.", "error")
        else:
            flash(f"Exam result #{result_id} marks updated successfully.", "success")
    except sqlite3.IntegrityError as exc:
        flash(_friendly_integrity_error(exc, "exam"), "error")
    finally:
        conn.close()
    return redirect(url_for("examinations"))


@app.route("/examinations/delete/<int:result_id>", methods=["POST"])
def delete_exam_result(result_id):
    conn = get_db_connection()
    try:
        cur = conn.execute("DELETE FROM ExamResult WHERE result_id = ?;", (result_id,))
        conn.commit()
        if cur.rowcount == 0:
            flash("Exam result not found.", "error")
        else:
            flash(f"Exam result #{result_id} deleted.", "success")
    except sqlite3.Error as exc:
        flash(f"Error deleting exam result: {exc}", "error")
    finally:
        conn.close()
    return redirect(url_for("examinations"))


# ---------------------------------------------------------------------------
# PAGE 6: SQL REPORTS
# ---------------------------------------------------------------------------
@app.route("/reports")
def reports():
    conn = get_db_connection()
    try:
        course_list = conn.execute(
            "SELECT course_id, title FROM Course ORDER BY course_id ASC;"
        ).fetchall()
    finally:
        conn.close()
    return render_template("reports.html", reports=REPORTS, courses=course_list)


@app.route("/api/reports/<report_id>", methods=["POST"])
def run_report_api(report_id):
    report = REPORTS_BY_ID.get(report_id)
    if not report:
        return jsonify({"error": f"Unknown report '{report_id}'."}), 404

    payload = request.get_json(silent=True) or {}
    params = ()

    if report["needs_course_param"]:
        course_id_raw = payload.get("course_id")
        if not course_id_raw:
            return jsonify({"error": "Please select a course to run Report 1."}), 400
        try:
            params = (int(course_id_raw),)
        except (TypeError, ValueError):
            return jsonify({"error": "Invalid course_id parameter."}), 400

    conn = get_db_connection()
    try:
        if report_id == "10":
            # Ensure the VIEW exists in SQLite before querying it
            view_exists = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='view' AND name='vw_student_performance';"
            ).fetchone()
            if not view_exists:
                conn.execute(report["view_ddl"])
                conn.commit()

        cursor = conn.execute(report["sql"], params)
        columns = [desc[0] for desc in cursor.description] if cursor.description else []
        rows = [[_format_cell(row[col]) for col in columns] for row in cursor.fetchall()]

        return jsonify(
            {
                "report_id": report_id,
                "columns": columns,
                "rows": rows,
                "row_count": len(rows),
            }
        )
    except sqlite3.Error as exc:
        return jsonify({"error": f"SQL execution error: {exc}"}), 500
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# PAGE 7: DATABASE DESIGN
# ---------------------------------------------------------------------------
@app.route("/database-design")
def database_design():
    conn = get_db_connection()
    try:
        fk_enabled = conn.execute("PRAGMA foreign_keys;").fetchone()[0]
        table_counts = {
            "Student": conn.execute("SELECT COUNT(*) FROM Student;").fetchone()[0],
            "Course": conn.execute("SELECT COUNT(*) FROM Course;").fetchone()[0],
            "Enrollment": conn.execute("SELECT COUNT(*) FROM Enrollment;").fetchone()[0],
            "ExamResult": conn.execute("SELECT COUNT(*) FROM ExamResult;").fetchone()[0],
        }
        view_exists = (
            conn.execute(
                "SELECT COUNT(*) FROM sqlite_master WHERE type='view' AND name='vw_student_performance';"
            ).fetchone()[0]
            > 0
        )
    finally:
        conn.close()

    return render_template(
        "database_design.html",
        fk_enabled=bool(fk_enabled),
        table_counts=table_counts,
        view_exists=view_exists,
    )


# ---------------------------------------------------------------------------
# HEALTH CHECK (Render / Production Monitoring)
# ---------------------------------------------------------------------------
@app.route("/health")
def health_check():
    """Verify Flask app responsiveness, SQLite connectivity, and FK enforcement."""
    conn = get_db_connection()
    try:
        conn.execute("SELECT 1;").fetchone()
        fk_enabled = bool(conn.execute("PRAGMA foreign_keys;").fetchone()[0])
        return (
            jsonify(
                {
                    "status": "ok",
                    "database": "connected",
                    "foreign_keys": fk_enabled,
                }
            ),
            200,
        )
    except sqlite3.Error as exc:
        return jsonify({"status": "error", "detail": str(exc)}), 500
    finally:
        conn.close()


if __name__ == "__main__":
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=app.config["DEBUG"], host=host, port=port)
