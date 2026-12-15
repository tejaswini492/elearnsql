-- ============================================================================
-- E-Learn: Sample Data (SQLite 3)
-- Satisfies all report and edge-case requirements:
--   * 12 students (>= 10)
--   * 6 courses (>= 5)
--   * Students not enrolled in any course (student_id 11, 12)
--   * Active, Completed, and Dropped enrollments
--   * Marks ranging between 0 and 100
--   * Courses with average marks > 60 (Courses 1, 2, 3, 4)
--   * Course with average marks <= 60 (Course 5: Computer Networks, avg = 53.50)
--   * Equal marks in the same course for DENSE_RANK() and tied toppers
-- ============================================================================

PRAGMA foreign_keys = ON;

-- ----------------------------------------------------------------------------
-- 1. Students (12 records)
-- ----------------------------------------------------------------------------
INSERT INTO Student (student_id, name, email, dept) VALUES
(1,  'Aarav Patel',      'aarav.patel@elearn.edu',      'Computer Science'),
(2,  'Diya Sharma',      'diya.sharma@elearn.edu',      'Computer Science'),
(3,  'Rohan Verma',      'rohan.verma@elearn.edu',      'Information Technology'),
(4,  'Meera Nair',       'meera.nair@elearn.edu',       'Data Science'),
(5,  'Kabir Joshi',      'kabir.joshi@elearn.edu',      'Computer Science'),
(6,  'Ananya Iyer',      'ananya.iyer@elearn.edu',      'Electronics'),
(7,  'Vivaan Gupta',     'vivaan.gupta@elearn.edu',     'Data Science'),
(8,  'Ishita Reddy',     'ishita.reddy@elearn.edu',     'Information Technology'),
(9,  'Siddharth Rao',    'siddharth.rao@elearn.edu',    'Electronics'),
(10, 'Priya Kulkarni',   'priya.kulkarni@elearn.edu',   'Computer Science'),
(11, 'Nikhil Menon',     'nikhil.menon@elearn.edu',     'Mechanical'),
(12, 'Tanvi Deshmukh',   'tanvi.deshmukh@elearn.edu',   'Civil');

-- ----------------------------------------------------------------------------
-- 2. Courses (6 records)
-- ----------------------------------------------------------------------------
INSERT INTO Course (course_id, title, instructor_name, duration_weeks) VALUES
(1, 'Database Management Systems',   'Prof. Ananya Sharma',  12),
(2, 'Python Programming',            'Dr. Vikram Mehta',     10),
(3, 'Web Application Development',   'Prof. Priya Nair',      8),
(4, 'Data Structures & Algorithms',  'Dr. Rajesh Kulkarni',  14),
(5, 'Computer Networks',             'Prof. Sneha Iyer',     10),
(6, 'Operating Systems',             'Dr. Arjun Verma',      12);

-- ----------------------------------------------------------------------------
-- 3. Enrollments (Active, Completed, Dropped; Students 11 & 12 unenrolled)
-- ----------------------------------------------------------------------------
INSERT INTO Enrollment (student_id, course_id, enroll_date, status) VALUES
-- Course 1: Database Management Systems
(1,  1, '2026-01-10', 'Completed'),
(2,  1, '2026-01-10', 'Completed'),
(3,  1, '2026-01-12', 'Completed'),
(4,  1, '2026-01-14', 'Active'),
(5,  1, '2026-01-15', 'Dropped'),

-- Course 2: Python Programming
(1,  2, '2026-01-18', 'Completed'),
(4,  2, '2026-01-19', 'Completed'),
(6,  2, '2026-01-20', 'Active'),
(7,  2, '2026-01-22', 'Completed'),
(8,  2, '2026-01-25', 'Active'),

-- Course 3: Web Application Development
(2,  3, '2026-02-01', 'Completed'),
(3,  3, '2026-02-02', 'Active'),
(8,  3, '2026-02-04', 'Completed'),
(9,  3, '2026-02-05', 'Dropped'),

-- Course 4: Data Structures & Algorithms
(1,  4, '2026-02-10', 'Completed'),
(5,  4, '2026-02-11', 'Active'),
(7,  4, '2026-02-12', 'Completed'),
(10, 4, '2026-02-14', 'Active'),

-- Course 5: Computer Networks (average marks <= 60)
(3,  5, '2026-02-20', 'Completed'),
(6,  5, '2026-02-21', 'Completed'),
(9,  5, '2026-02-22', 'Active'),
(10, 5, '2026-02-23', 'Active'),

-- Course 6: Operating Systems (enrollments with pending exams for NULL demo in VIEW)
(2,  6, '2026-03-01', 'Active'),
(7,  6, '2026-03-02', 'Active');

-- ----------------------------------------------------------------------------
-- 4. Exam Results
-- Course 1 avg: (92 + 92 + 78 + 68) / 4 = 82.50 (> 60, tied toppers 92.00)
-- Course 2 avg: (85 + 85 + 74 + 62 + 90) / 5 = 79.20 (> 60, tied 85.00)
-- Course 3 avg: (88 + 72 + 88) / 3 = 82.67 (> 60, tied toppers 88.00)
-- Course 4 avg: (76 + 64 + 95 + 55) / 4 = 72.50 (> 60)
-- Course 5 avg: (58 + 44 + 60 + 52) / 4 = 53.50 (<= 60)
-- ----------------------------------------------------------------------------
INSERT INTO ExamResult (student_id, course_id, marks) VALUES
-- Course 1
(1,  1, 92.00),
(2,  1, 92.00),
(3,  1, 78.00),
(4,  1, 68.00),

-- Course 2
(1,  2, 85.00),
(4,  2, 85.00),
(6,  2, 74.00),
(7,  2, 62.00),
(8,  2, 90.00),

-- Course 3
(2,  3, 88.00),
(3,  3, 72.00),
(8,  3, 88.00),

-- Course 4
(1,  4, 76.00),
(5,  4, 64.00),
(7,  4, 95.00),
(10, 4, 55.00),

-- Course 5 (Avg = 53.50 <= 60)
(3,  5, 58.00),
(6,  5, 44.00),
(9,  5, 60.00),
(10, 5, 52.00);
