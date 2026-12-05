-- ============================================================
-- Seed data for attendance_db (Smart Facial Recognition Attendance)
-- Run AFTER the Alembic migrations have created the tables.
-- Usage:  psql -h 127.0.0.1 -U <user> -d attendance_db -f seed.sql
--    or:  open in DBeaver SQL Editor and run as script (Alt+X)
-- ============================================================

BEGIN;

-- 0. Clean old seed data (comment out if you want to keep existing rows)
TRUNCATE attendance_records, sessions, schedules, group_members,
         face_embeddings, persons, groups, subjects, semesters,
         academic_years, audit_logs, users
RESTART IDENTITY CASCADE;

-- 1. Staff accounts
--    password_hash is a PLACEHOLDER. Generate real hashes in Python:
--    from passlib.hash import argon2; argon2.hash("your-password")
INSERT INTO users (username, password_hash, full_name, role) VALUES
    ('admin',    'REPLACE_WITH_REAL_HASH', 'System Admin',  'admin'),
    ('teacher1', 'REPLACE_WITH_REAL_HASH', 'Teacher One',   'teacher');

-- 2. Academic calendar
INSERT INTO academic_years (name, start_date, end_date) VALUES
    ('2026-2027', '2026-10-05', '2027-07-31');

INSERT INTO semesters (academic_year_id, name, start_date, end_date) VALUES
    (1, 'Semester 1', '2026-10-05', '2027-01-29'),
    (1, 'Semester 2', '2027-02-15', '2027-07-02');

-- 3. Groups and subjects
INSERT INTO groups (name, group_type, description) VALUES
    ('CS-Y3-A', 'class',      'Computer Science, Year 3, Group A'),
    ('HR',      'department', 'Human Resources');

INSERT INTO subjects (code, name) VALUES
    ('DB101',   'Database Design'),
    ('MATH201', 'Discrete Mathematics'),
    ('STAT301', 'Probability and Statistics');

-- 4. People (embeddings are added later by the AI enrollment step)
INSERT INTO persons (code, full_name, date_of_birth, person_type) VALUES
    ('ITC-2026-0001', 'Sok Dara',      '2004-03-12', 'student'),
    ('ITC-2026-0002', 'Chan Sreyneang','2004-07-25', 'student'),
    ('ITC-2026-0003', 'Vannak Rith',   '2003-11-02', 'student'),
    ('ITC-2026-0004', 'Lim Sopheak',   '2004-01-18', 'student'),
    ('ITC-2026-0005', 'Mony Kanha',    '2004-09-30', 'student'),
    ('ITC-2026-0006', 'Heng Bopha',    '2003-12-09', 'student'),
    ('EMP-0001',      'Ouk Samnang',   '1990-05-14', 'employee');

INSERT INTO group_members (group_id, person_id)
SELECT 1, id FROM persons WHERE person_type = 'student';

INSERT INTO group_members (group_id, person_id)
SELECT 2, id FROM persons WHERE person_type = 'employee';

-- 5. Weekly timetable for CS-Y3-A in Semester 1 (weekday: 1 = Monday)
INSERT INTO schedules (group_id, subject_id, teacher_id, semester_id, weekday, start_time, end_time, room) VALUES
    (1, 1, 2, 1, 1, '08:00', '10:00', 'Room 101'),   -- Mon  Database Design
    (1, 2, 2, 1, 3, '10:00', '12:00', 'Room 102'),   -- Wed  Discrete Math
    (1, 3, 2, 1, 5, '08:00', '10:00', 'Room 101');   -- Fri  Statistics

-- 6. Generate sessions from schedules, from semester start up to today
INSERT INTO sessions (schedule_id, session_date, status)
SELECT sc.id,
       d::date,
       CASE WHEN d::date < CURRENT_DATE THEN 'closed' ELSE 'open' END
FROM schedules sc
JOIN semesters se ON se.id = sc.semester_id
CROSS JOIN LATERAL generate_series(
        se.start_date::timestamp,
        LEAST(se.end_date, CURRENT_DATE)::timestamp,
        interval '1 day') AS d
WHERE EXTRACT(ISODOW FROM d) = sc.weekday
ON CONFLICT (schedule_id, session_date) DO NOTHING;

-- 7. Fake attendance for closed sessions (~80% present, 10% late, 10% absent)
--    Cambodia time is used to build check-in timestamps; stored as TIMESTAMPTZ.
INSERT INTO attendance_records (session_id, person_id, status, checked_in_at, method, confidence)
SELECT x.session_id,
       x.person_id,
       CASE WHEN x.r < 0.80 THEN 'present'
            WHEN x.r < 0.90 THEN 'late'
            ELSE 'absent' END,
       CASE WHEN x.r < 0.80 THEN ((x.session_date + x.start_time) AT TIME ZONE 'Asia/Phnom_Penh')
                                 + x.r2 * interval '10 minutes'
            WHEN x.r < 0.90 THEN ((x.session_date + x.start_time) AT TIME ZONE 'Asia/Phnom_Penh')
                                 + interval '11 minutes' + x.r2 * interval '30 minutes'
            ELSE NULL END,
       CASE WHEN x.r < 0.90 THEN 'face' ELSE 'auto' END,
       CASE WHEN x.r < 0.90 THEN round((0.55 + x.r2 * 0.35)::numeric, 2)::real ELSE NULL END
FROM (
    SELECT s.id AS session_id, gm.person_id, s.session_date, sc.start_time,
           random() AS r, random() AS r2
    FROM sessions s
    JOIN schedules sc     ON sc.id = s.schedule_id
    JOIN group_members gm ON gm.group_id = sc.group_id
    WHERE s.status = 'closed'
) x
ON CONFLICT (session_id, person_id) DO NOTHING;

COMMIT;

-- ============================================================
-- Quick checks
-- ============================================================
SELECT 'persons' AS tbl, COUNT(*) FROM persons
UNION ALL SELECT 'sessions',           COUNT(*) FROM sessions
UNION ALL SELECT 'attendance_records', COUNT(*) FROM attendance_records;

-- Attendance rate per person for Semester 1, group CS-Y3-A
SELECT p.code,
       p.full_name,
       COUNT(*) FILTER (WHERE a.status IN ('present', 'late')) AS attended,
       COUNT(*)                                                AS total_sessions,
       ROUND(100.0 * COUNT(*) FILTER (WHERE a.status IN ('present', 'late'))
             / NULLIF(COUNT(*), 0), 1)                         AS attendance_rate
FROM attendance_records a
JOIN sessions  s  ON s.id  = a.session_id
JOIN schedules sc ON sc.id = s.schedule_id
JOIN persons   p  ON p.id  = a.person_id
WHERE sc.semester_id = 1
  AND sc.group_id    = 1
GROUP BY p.id
ORDER BY attendance_rate;
