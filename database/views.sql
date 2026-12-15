-- ============================================================================
-- E-Learn: Database Views (SQLite 3)
-- ============================================================================

DROP VIEW IF EXISTS vw_student_performance;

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
