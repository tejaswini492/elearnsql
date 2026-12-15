-- ============================================================================
-- E-Learn: E-Learning and Online Examination Management System
-- Database Schema (SQLite 3)
-- ============================================================================

PRAGMA foreign_keys = ON;

-- Drop dependent tables first to ensure clean re-initialization
DROP TABLE IF EXISTS ExamResult;
DROP TABLE IF EXISTS Enrollment;
DROP TABLE IF EXISTS Course;
DROP TABLE IF EXISTS Student;

-- ----------------------------------------------------------------------------
-- TABLE 1: Student
-- ----------------------------------------------------------------------------
CREATE TABLE Student (
    student_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE,
    dept VARCHAR(50) NOT NULL
);

-- ----------------------------------------------------------------------------
-- TABLE 2: Course
-- ----------------------------------------------------------------------------
CREATE TABLE Course (
    course_id INTEGER PRIMARY KEY AUTOINCREMENT,
    title VARCHAR(100) NOT NULL,
    instructor_name VARCHAR(100) NOT NULL,
    duration_weeks INTEGER NOT NULL CHECK (duration_weeks > 0)
);

-- ----------------------------------------------------------------------------
-- TABLE 3: Enrollment
-- Composite Primary Key: (student_id, course_id)
-- ----------------------------------------------------------------------------
CREATE TABLE Enrollment (
    student_id INTEGER NOT NULL,
    course_id INTEGER NOT NULL,
    enroll_date DATE NOT NULL,
    status VARCHAR(20) NOT NULL CHECK (status IN ('Active', 'Completed', 'Dropped')),
    PRIMARY KEY (student_id, course_id),
    FOREIGN KEY (student_id) REFERENCES Student(student_id) ON DELETE CASCADE,
    FOREIGN KEY (course_id) REFERENCES Course(course_id) ON DELETE CASCADE
);

-- ----------------------------------------------------------------------------
-- TABLE 4: ExamResult
-- Composite Foreign Key references Enrollment(student_id, course_id)
-- ----------------------------------------------------------------------------
CREATE TABLE ExamResult (
    result_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    course_id INTEGER NOT NULL,
    marks DECIMAL(5,2) NOT NULL CHECK (marks BETWEEN 0 AND 100),
    UNIQUE (student_id, course_id),
    FOREIGN KEY (student_id, course_id) REFERENCES Enrollment(student_id, course_id) ON DELETE CASCADE
);
