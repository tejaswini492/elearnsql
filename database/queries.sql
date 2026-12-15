-- ============================================================================
-- E-Learn: Required SQL Reports & Bonus Window Function Query (SQLite 3)
-- ============================================================================

-- REPORT 1: List students enrolled in a given course sorted by name.
-- SQL Concepts: WHERE, JOIN, ORDER BY (parameterized with ?)
SELECT s.student_id, s.name, s.email, s.dept
FROM Student s
JOIN Enrollment e ON s.student_id = e.student_id
WHERE e.course_id = ?
ORDER BY s.name ASC;

-- REPORT 2: Number of students enrolled per course.
-- SQL Concepts: LEFT JOIN, GROUP BY, COUNT()
SELECT c.course_id, c.title,
       COUNT(e.student_id) AS total_students
FROM Course c
LEFT JOIN Enrollment e ON c.course_id = e.course_id
GROUP BY c.course_id, c.title;

-- REPORT 3: Average marks per course.
-- SQL Concepts: AVG(), GROUP BY
SELECT c.course_id, c.title,
       AVG(er.marks) AS average_marks
FROM Course c
JOIN ExamResult er ON c.course_id = er.course_id
GROUP BY c.course_id, c.title;

-- REPORT 4: Courses with average marks above 60.
-- SQL Concepts: HAVING, GROUP BY, AVG()
SELECT c.course_id, c.title,
       AVG(er.marks) AS average_marks
FROM Course c
JOIN ExamResult er ON c.course_id = er.course_id
GROUP BY c.course_id, c.title
HAVING AVG(er.marks) > 60;

-- REPORT 5: Student + Course + Marks report.
-- SQL Concept: INNER JOIN
SELECT s.student_id, s.name,
       c.title, er.marks
FROM Student s
JOIN ExamResult er ON s.student_id = er.student_id
JOIN Course c ON er.course_id = c.course_id;

-- REPORT 6: Students not enrolled in any course.
-- SQL Concepts: LEFT JOIN, IS NULL
SELECT s.student_id, s.name, s.email, s.dept
FROM Student s
LEFT JOIN Enrollment e ON s.student_id = e.student_id
WHERE e.student_id IS NULL;

-- REPORT 7: Topper of each course (includes ties).
-- SQL Concepts: Subquery, MAX()
SELECT c.title, s.name, er.marks
FROM ExamResult er
JOIN Student s ON er.student_id = s.student_id
JOIN Course c ON er.course_id = c.course_id
WHERE er.marks = (
    SELECT MAX(er2.marks)
    FROM ExamResult er2
    WHERE er2.course_id = er.course_id
);

-- REPORT 8: Students scoring above their course average.
-- SQL Concept: Correlated Subquery
SELECT s.name, c.title, er.marks
FROM ExamResult er
JOIN Student s ON er.student_id = s.student_id
JOIN Course c ON er.course_id = c.course_id
WHERE er.marks > (
    SELECT AVG(er2.marks)
    FROM ExamResult er2
    WHERE er2.course_id = er.course_id
);

-- REPORT 9: Students who completed a course.
-- SQL Concepts: JOIN, WHERE status filtering
SELECT s.student_id, s.name,
       c.title, e.enroll_date, e.status
FROM Student s
JOIN Enrollment e ON s.student_id = e.student_id
JOIN Course c ON e.course_id = c.course_id
WHERE e.status = 'Completed';

-- REPORT 10: Query the MySQL/SQLite VIEW vw_student_performance.
-- SQL Concept: VIEW (SELECT * FROM view)
SELECT * FROM vw_student_performance;

-- BONUS REPORT: DENSE_RANK() students by marks within each course.
-- SQL Concept: Window Function (DENSE_RANK() OVER PARTITION BY ... ORDER BY ...)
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
