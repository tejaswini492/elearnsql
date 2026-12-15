# E-Learn — E-Learning and Online Examination Management System

A database-centric full-stack web application built with **Python Flask** and **SQLite 3** (`sqlite3`) to demonstrate core Relational Database Management System (RDBMS) design, referential integrity constraints, CRUD operations, SQL views, subqueries, aggregations, and window functions through a clean web interface.

---

## Table of Contents

1. [Project Introduction & Objectives](#1-project-introduction--objectives)
2. [Problem Statement](#2-problem-statement)
3. [Technology Stack](#3-technology-stack)
4. [Website Features](#4-website-features)
5. [Database Schema & Four Tables](#5-database-schema--four-tables)
6. [ER Diagram (Chen Notation)](#6-er-diagram-chen-notation)
7. [Relational Mapping](#7-relational-mapping)
8. [Keys & Integrity Constraints](#8-keys--integrity-constraints)
9. [SQL Assignment Queries & Bonus Window Function](#9-sql-assignment-queries--bonus-window-function)
10. [Application Architecture](#10-application-architecture)
11. [Project Screenshots](#11-project-screenshots)
12. [Windows Installation & Run Instructions](#12-windows-installation--run-instructions)
13. [Project Folder Structure](#13-project-folder-structure)
14. [Verified Testing Details](#14-verified-testing-details)

---

## 1. Project Introduction & Objectives

**E-Learn** is designed as an academic SQL/DBMS project where SQLite acts as the single source of truth and the web application serves as a transparent interface to perform real SQL operations and inspect live query results.

### Objectives
- Design a normalized 4-table relational database (`Student`, `Course`, `Enrollment`, `ExamResult`).
- Enforce relational integrity directly in SQLite using `PRAGMA foreign_keys = ON`, Primary Keys, Foreign Keys (`ON DELETE CASCADE`), a Composite Primary Key, a Composite Foreign Key, `UNIQUE` constraints, and `CHECK` constraints.
- Execute all CRUD operations using parameterized SQL queries (`?` placeholders) to prevent SQL injection.
- Demonstrate 10 core SQL queries (joins, aggregations, `HAVING`, `IS NULL`, subqueries, correlated subqueries, `CREATE VIEW`) plus a `DENSE_RANK()` window function live in the browser.
- Present an accurate **Chen Notation ER Diagram** and **Relational Mapping** directly inside the application.

---

## 2. Problem Statement

Managing students, courses, course enrollments, and examination scores without strict database-level constraints leads to duplicate enrollments, orphaned marks for unenrolled students, invalid score entries, and inconsistent reporting. E-Learn solves this by enforcing business rules at the schema level and providing live SQL analytics and verification reports.

---

## 3. Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Database** | SQLite 3 (`sqlite3` built-in) | Relational storage, constraints, `VIEW`, window functions (`PRAGMA foreign_keys = ON`) |
| **Backend** | Python 3.11+ & Flask | Routing, parameterized SQL execution, error translation, JSON API for reports |
| **Frontend** | HTML5, CSS3, Vanilla JavaScript | Responsive sidebar UI, modals, live AJAX report runner |
| **Charts** | Chart.js | Dashboard bar and doughnut visualizations backed by SQLite queries |
| **Production Server** | Gunicorn | WSGI hosting (configured in `render.yaml`) |

---

## 4. Website Features

1. **Dashboard (`/`)** — Live KPI cards (`Total Students`, `Total Courses`, `Total Enrollments`, `Total Exam Results`, `Average Marks`, `Completed Enrollments`) and 3 Chart.js charts queried directly from SQLite.
2. **Student Management (`/students`)** — Add, View, Search (by ID, name, email, or department), Update (modal), and Delete students (`ON DELETE CASCADE`).
3. **Course Management (`/courses`)** — Add, View, Search (by ID, title, or instructor), Update, and Delete courses with `CHECK (duration_weeks > 0)`.
4. **Enrollment Management (`/enrollments`)** — Enroll students into courses with date and status (`Active`, `Completed`, `Dropped`), update status, delete enrollments, and reject duplicate `(student_id, course_id)` pairs via the Composite Primary Key.
5. **Examination Management (`/examinations`)** — Enter and update examination marks (`0–100`), reject marks outside `0–100` (`CHECK` constraint), and block marks for unenrolled `(student_id, course_id)` pairs (`FOREIGN KEY` constraint confirming a matching `Enrollment` row exists).
6. **SQL Reports (`/reports`)** — Displays the SQL query, concept badge, explanation, **Run Query** button, and live SQLite output table for all 10 required reports plus the `DENSE_RANK()` bonus query.
7. **Database Design (`/database-design`)** — Interactive SVG **Chen Notation ER Diagram**, symbol legend, **Relational Schema / Mapping**, live row counts, and constraint explanations.

---

## 5. Database Schema & Four Tables

Defined in [`database/schema.sql`](database/schema.sql):

### 1. `Student`
| Column | Type | Constraints |
|---|---|---|
| `student_id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` |
| `name` | `VARCHAR(100)` | `NOT NULL` |
| `email` | `VARCHAR(100)` | `UNIQUE` |
| `dept` | `VARCHAR(50)` | `NOT NULL` |

### 2. `Course`
| Column | Type | Constraints |
|---|---|---|
| `course_id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` |
| `title` | `VARCHAR(100)` | `NOT NULL` |
| `instructor_name` | `VARCHAR(100)` | `NOT NULL` |
| `duration_weeks` | `INTEGER` | `NOT NULL`, `CHECK (duration_weeks > 0)` |

### 3. `Enrollment`
| Column | Type | Constraints |
|---|---|---|
| `student_id` | `INTEGER` | `NOT NULL`, Composite `PRIMARY KEY`, `FOREIGN KEY -> Student(student_id) ON DELETE CASCADE` |
| `course_id` | `INTEGER` | `NOT NULL`, Composite `PRIMARY KEY`, `FOREIGN KEY -> Course(course_id) ON DELETE CASCADE` |
| `enroll_date` | `DATE` | `NOT NULL` |
| `status` | `VARCHAR(20)` | `NOT NULL`, `CHECK (status IN ('Active', 'Completed', 'Dropped'))` |

### 4. `ExamResult`
| Column | Type | Constraints |
|---|---|---|
| `result_id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` |
| `student_id` | `INTEGER` | `NOT NULL` |
| `course_id` | `INTEGER` | `NOT NULL` |
| `marks` | `DECIMAL(5,2)` | `NOT NULL`, `CHECK (marks BETWEEN 0 AND 100)` |

**Table-level composite constraints on `ExamResult`:**
- `UNIQUE(student_id, course_id)` — ensures at most one examination result per `(student_id, course_id)` enrollment.
- `FOREIGN KEY (student_id, course_id) REFERENCES Enrollment(student_id, course_id) ON DELETE CASCADE` — ensures a matching enrollment record exists in `Enrollment` (without enforcing a specific enrollment `status` such as `Active` or `Completed`).

---

## 6. ER Diagram (Chen Notation)

The Database Design page renders an SVG **Chen Notation ER Diagram** using standard academic symbols:

- **Rectangles (Entities):** `STUDENT` (left), `ENROLLMENT` (center associative entity), `COURSE` (right), and `EXAM_RESULT` (below `ENROLLMENT`).
- **Ovals / Ellipses (Attributes):** All 16 attributes attached cleanly to their respective entities, with **underlined attribute names** denoting Primary Keys (`student_id`, `course_id`, `result_id`) and explicit `(FK)`, `(PK, FK)`, and `(UNIQUE)` annotations.
- **Rhombus / Diamonds (Relationships) & Cardinalities:**
  - `STUDENT` (`1`) — **MAKES** — (`N`) `ENROLLMENT` *(One-to-Many)*
  - `COURSE` (`1`) — **HAS** — (`N`) `ENROLLMENT` *(One-to-Many)*
  - `ENROLLMENT` (`1`) — **HAS_RESULT** — (`0..1`) `EXAM_RESULT` *(One-to-Zero-or-One)*

---

## 7. Relational Mapping

Mapped directly from the Chen ER model to normalized relational tables:

- `STUDENT(student_id PK, name, email UNIQUE, dept)`
- `COURSE(course_id PK, title, instructor_name, duration_weeks)`
- `ENROLLMENT(student_id PK/FK, course_id PK/FK, enroll_date, status)`
- `EXAM_RESULT(result_id PK, student_id FK, course_id FK, marks, UNIQUE(student_id, course_id))`

---

## 8. Keys & Integrity Constraints

- **Primary Key (PK):** Uniquely identifies each record (`Student.student_id`, `Course.course_id`, `ExamResult.result_id`).
- **Composite Primary Key:** `PRIMARY KEY (student_id, course_id)` in `Enrollment` allows a student to enroll in multiple courses while preventing duplicate enrollment in the same course.
- **Foreign Key (FK) & `ON DELETE CASCADE`:** `Enrollment` references `Student` and `Course`; deleting a student or course cascades to remove dependent enrollments and exam results.
- **Composite Foreign Key:** `FOREIGN KEY (student_id, course_id) REFERENCES Enrollment(student_id, course_id)` in `ExamResult` ensures a matching enrollment record exists in `Enrollment` before marks can be stored, though it does not enforce a particular enrollment `status` (`Active` or `Completed`).
- **UNIQUE Constraint:** Enforced on `Student.email` and as a table-level composite constraint `UNIQUE(student_id, course_id)` on `ExamResult` (at most one exam result per enrollment).
- **CHECK Constraints:**
  - `CHECK (duration_weeks > 0)` on `Course`
  - `CHECK (status IN ('Active', 'Completed', 'Dropped'))` on `Enrollment`
  - `CHECK (marks BETWEEN 0 AND 100)` on `ExamResult`

---

## 9. SQL Assignment Queries & Bonus Window Function

The 10 assignment queries and bonus query are stored in [`database/queries.sql`](database/queries.sql), while the `CREATE VIEW vw_student_performance` definition is stored separately in [`database/views.sql`](database/views.sql):

1. **Report 1 (`WHERE`, `JOIN`, `ORDER BY`):**
   ```sql
   SELECT s.student_id, s.name, s.email, s.dept
   FROM Student s
   JOIN Enrollment e ON s.student_id = e.student_id
   WHERE e.course_id = ?
   ORDER BY s.name ASC;
   ```
2. **Report 2 (`LEFT JOIN`, `GROUP BY`, `COUNT()`):**
   ```sql
   SELECT c.course_id, c.title,
          COUNT(e.student_id) AS total_students
   FROM Course c
   LEFT JOIN Enrollment e ON c.course_id = e.course_id
   GROUP BY c.course_id, c.title;
   ```
3. **Report 3 (`AVG()`, `GROUP BY`):**
   ```sql
   SELECT c.course_id, c.title,
          AVG(er.marks) AS average_marks
   FROM Course c
   JOIN ExamResult er ON c.course_id = er.course_id
   GROUP BY c.course_id, c.title;
   ```
4. **Report 4 (`HAVING`, `GROUP BY`, `AVG()`):**
   ```sql
   SELECT c.course_id, c.title,
          AVG(er.marks) AS average_marks
   FROM Course c
   JOIN ExamResult er ON c.course_id = er.course_id
   GROUP BY c.course_id, c.title
   HAVING AVG(er.marks) > 60;
   ```
5. **Report 5 (`INNER JOIN`):**
   ```sql
   SELECT s.student_id, s.name,
          c.title, er.marks
   FROM Student s
   JOIN ExamResult er ON s.student_id = er.student_id
   JOIN Course c ON er.course_id = c.course_id;
   ```
6. **Report 6 (`LEFT JOIN`, `IS NULL`):**
   ```sql
   SELECT s.student_id, s.name, s.email, s.dept
   FROM Student s
   LEFT JOIN Enrollment e ON s.student_id = e.student_id
   WHERE e.student_id IS NULL;
   ```
7. **Report 7 (`Subquery`, `MAX()`, including ties):**
   ```sql
   SELECT c.title, s.name, er.marks
   FROM ExamResult er
   JOIN Student s ON er.student_id = s.student_id
   JOIN Course c ON er.course_id = c.course_id
   WHERE er.marks = (
       SELECT MAX(er2.marks)
       FROM ExamResult er2
       WHERE er2.course_id = er.course_id
   );
   ```
8. **Report 8 (`Correlated Subquery`):**
   ```sql
   SELECT s.name, c.title, er.marks
   FROM ExamResult er
   JOIN Student s ON er.student_id = s.student_id
   JOIN Course c ON er.course_id = c.course_id
   WHERE er.marks > (
       SELECT AVG(er2.marks)
       FROM ExamResult er2
       WHERE er2.course_id = er.course_id
   );
   ```
9. **Report 9 (`WHERE` status filtering + `JOIN`):**
   ```sql
   SELECT s.student_id, s.name,
          c.title, e.enroll_date, e.status
   FROM Student s
   JOIN Enrollment e ON s.student_id = e.student_id
   JOIN Course c ON e.course_id = c.course_id
   WHERE e.status = 'Completed';
   ```
10. **Report 10 (`vw_student_performance`):**
    The `CREATE VIEW vw_student_performance` statement is defined in [`database/views.sql`](database/views.sql) (executed during database initialization):
    ```sql
    CREATE VIEW vw_student_performance AS
    SELECT
        s.student_id,
        s.name AS student_name,
        s.dept,
        c.course_id,
        c.title AS course_title,
        er.marks,
        e.status
    FROM Student s
    JOIN Enrollment e ON s.student_id = e.student_id
    JOIN Course c ON e.course_id = c.course_id
    LEFT JOIN ExamResult er
        ON e.student_id = er.student_id
        AND e.course_id = er.course_id;
    ```
    The query in [`database/queries.sql`](database/queries.sql) used to retrieve data from the view is:
    ```sql
    SELECT * FROM vw_student_performance;
    ```
11. **Bonus Report (`DENSE_RANK()` Window Function):**
    ```sql
    SELECT
        c.title,
        s.name,
        er.marks,
        DENSE_RANK() OVER (
            PARTITION BY er.course_id
            ORDER BY er.marks DESC
        ) AS course_rank
    FROM ExamResult er
    JOIN Student s ON er.student_id = s.student_id
    JOIN Course c ON er.course_id = c.course_id;
    ```

---

## 10. Application Architecture

```text
Browser (HTML / CSS / JS / Chart.js)
   │
   ├── Page Requests (GET / POST) ───────────────────────► Flask App (app.py)
   └── AJAX SQL Runner (POST /api/reports/<report_id>) ──►   │
                                                             │ Parameterized SQL (?)
                                                             ▼
                                                  db_connection.py (PRAGMA foreign_keys = ON)
                                                             │
                                                             ▼
                                                  SQLite 3 Database (elearning.db)
                                                  [Initialized from schema.sql, views.sql, sample_data.sql]
```

- **`db_connection.py`:** Manages SQLite connections, enforces `PRAGMA foreign_keys = ON` per connection, and initializes the database only when tables do not yet exist (preserving user data across restarts).
- **`app.py`:** Implements 7 pages (about 21 routes), input validation, `sqlite3.IntegrityError` translation into user-friendly constraint messages, `POST /api/reports/<report_id>`, and `GET /health`.
- **`templates/` & `static/`:** Jinja2 templates extending `base.html` with a clean light theme (white/soft-grey surfaces, kelly green and lime accents).

---

## 11. Project Screenshots

### 1. Dashboard
![E-Learn Dashboard](assets/screenshots/dashboard.png)
Live KPI summary cards and three Chart.js charts (Students Enrolled per Course, Average Marks per Course, Enrollment Status Distribution) queried directly from SQLite.

### 2. Student Management
![Student Management](assets/screenshots/students.png)
Create, view, search, update, and delete student records with `UNIQUE` email validation and cascading deletes.

### 3. Course Management
![Course Management](assets/screenshots/courses.png)
Manage the course catalog with live search, modal updates, and `CHECK (duration_weeks > 0)` enforcement.

### 4. Enrollment Management
![Enrollment Management](assets/screenshots/enrollments.png)
Enroll students in courses, update enrollment status (`Active`, `Completed`, `Dropped`), and prevent duplicate enrollments via the Composite Primary Key `(student_id, course_id)`.

### 5. Examination Management
![Examination Management](assets/screenshots/examinations.png)
Enter and update examination marks with `CHECK (marks BETWEEN 0 AND 100)` validation and Composite Foreign Key verification ensuring only enrolled students can receive marks.

### 6. SQL Reports (Queries 1–10)
![SQL Reports](assets/screenshots/sql-reports.png)
Interactive SQL report cards displaying each query, SQL concept tag, parameterized course filter, and live SQLite result table.

### 7. SQL Reports — Bonus `DENSE_RANK()` Window Function
![SQL Reports DENSE_RANK Bonus](assets/screenshots/sql-reports-dense-rank.png)
Live execution of the `DENSE_RANK() OVER (PARTITION BY er.course_id ORDER BY er.marks DESC)` bonus query showing tied students receiving identical ranks without gaps.

### 8. Database Design — Chen Notation ER Diagram
![Chen Notation ER Diagram](assets/screenshots/er-diagram.png)
Complete Chen Notation ER Diagram showing all 4 entity rectangles, 16 attribute ovals, underlined primary keys, foreign key labels, 3 relationship diamonds (`MAKES`, `HAS`, `HAS_RESULT`), cardinalities (`1:N`, `1:0..1`), and symbol legend.

### 9. Database Design — Relational Mapping & Integrity Constraints
![Relational Mapping](assets/screenshots/relational-mapping.png)
Normalized relational schemas, structured 2×2 table cards with live row counts, relationship reference rules, and constraint explanations.

---

## 12. Windows Installation & Run Instructions

Open **Windows PowerShell** inside the project directory:

```powershell
# 1. Create and activate a virtual environment (optional)
python -m venv venv
.\venv\Scripts\Activate.ps1

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Initialize (or reset) the SQLite database from SQL scripts
python db_connection.py --reset

# 4. Start the Flask application
python app.py
```

Open **`http://127.0.0.1:5000`** in Google Chrome.

> **Environment Configuration Note:** [`.env.example`](.env.example) is a configuration template only. The application reads `DATABASE_PATH`, `FLASK_DEBUG`, and `FLASK_SECRET_KEY` directly from `os.environ` and does **not** automatically load `.env` files. Set any needed environment variables directly in your PowerShell session (for example, `$env:FLASK_DEBUG="true"; python app.py`) or in your hosting platform (such as Render via `render.yaml`). Production deployment uses Gunicorn via `render.yaml` and `GET /health`.

---

## 13. Project Folder Structure

```text
elearnsql/
├── assets/
│   └── screenshots/
│       ├── dashboard.png
│       ├── students.png
│       ├── courses.png
│       ├── enrollments.png
│       ├── examinations.png
│       ├── sql-reports.png
│       ├── sql-reports-dense-rank.png
│       ├── er-diagram.png
│       └── relational-mapping.png
├── database/
│   ├── schema.sql
│   ├── sample_data.sql
│   ├── queries.sql
│   └── views.sql
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── students.html
│   ├── courses.html
│   ├── enrollments.html
│   ├── examinations.html
│   ├── reports.html
│   └── database_design.html
├── .env.example
├── .gitignore
├── app.py
├── db_connection.py
├── README.md
├── render.yaml
└── requirements.txt
```

---

## 14. Verified Testing Details

- **Database & Constraints:** Verified `PRAGMA foreign_keys = ON`, `CHECK (marks BETWEEN 0 AND 100)` rejection (`-5` and `105`), `CHECK (duration_weeks > 0)` rejection, `UNIQUE` email rejection, Composite Primary Key duplicate enrollment rejection, and Composite Foreign Key rejection of marks for unenrolled students.
- **CRUD & Pages:** Verified HTTP `200` across all 7 pages, Student/Course/Enrollment/Examination CRUD workflows, and `/health` (`{"database": "connected", "foreign_keys": true, "status": "ok"}`).
- **SQL Reports:** Verified live execution and expected outputs for all **10 required SQL queries** (including `vw_student_performance` with `NULL` marks for unexamined enrollments and tied toppers in Report 7) plus the **`DENSE_RANK()`** bonus query (`92 -> 1`, `92 -> 1`, `78 -> 2`, `68 -> 3`).
- **Persistence:** Verified `init_db(reset=False)` creates sample data only on first database creation and preserves records across server restarts.
