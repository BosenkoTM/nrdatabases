-- Демонстрационная база данных demo_db (PostgreSQL): сквозной пример «Колледж: производственная практика».
-- Объектно-реляционная часть (гл. 2, ЛР 3) и реляционная схема в 3НФ (табл. 1.4, ЛР 1).
-- Выполняется сценарием stand/load_demo.sh pg; повторный запуск пересоздаёт базу с исходными данными.
\set ON_ERROR_STOP on
DROP SCHEMA IF EXISTS public CASCADE;
CREATE SCHEMA public;

-- 1. Анкеты студентов с гибким профилем jsonb (гл. 2)
CREATE TABLE students (
    student_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    full_name  TEXT NOT NULL,
    group_code VARCHAR(16) NOT NULL,
    profile    JSONB NOT NULL,
    CONSTRAINT chk_profile_skills_array CHECK (jsonb_typeof(profile -> 'skills') = 'array'),
    CONSTRAINT chk_profile_contacts CHECK (profile ? 'contacts')
);
\copy students (full_name, group_code, profile) FROM '/tmp/demo/students.csv' CSV HEADER
CREATE INDEX idx_students_profile_path_gin ON students USING gin (profile jsonb_path_ops);
CREATE INDEX idx_students_email_btree ON students ((profile -> 'contacts' ->> 'email'));

-- 2. Реляционная схема в 3НФ (табл. 1.4)
CREATE TABLE study_group (group_code VARCHAR(16) PRIMARY KEY, specialty TEXT NOT NULL);
CREATE TABLE student (student_id BIGINT PRIMARY KEY, full_name TEXT NOT NULL, group_code VARCHAR(16) NOT NULL,
                      email TEXT, phone TEXT);
CREATE TABLE competence (code VARCHAR(16) PRIMARY KEY, title TEXT NOT NULL);
CREATE TABLE student_competence (student_id BIGINT, code VARCHAR(16), level SMALLINT CHECK (level BETWEEN 1 AND 5),
                                 confirmed_at DATE, PRIMARY KEY (student_id, code));
CREATE TABLE enterprise (inn VARCHAR(10) PRIMARY KEY, title TEXT NOT NULL, quota INT NOT NULL CHECK (quota >= 0));
CREATE TABLE enterprise_location (location_id SERIAL PRIMARY KEY, inn VARCHAR(10) NOT NULL, city TEXT, address TEXT);
CREATE TABLE mentor (mentor_id SERIAL PRIMARY KEY, inn VARCHAR(10) NOT NULL, full_name TEXT NOT NULL, phone TEXT);
CREATE TABLE enterprise_requirement (inn VARCHAR(10), code VARCHAR(16), min_level SMALLINT, PRIMARY KEY (inn, code));
CREATE TABLE placement (placement_id BIGINT PRIMARY KEY, student_id BIGINT NOT NULL, inn VARCHAR(10) NOT NULL,
                        mentor_id INT, term_start DATE, term_end DATE);
CREATE TABLE report (report_id VARCHAR(16) PRIMARY KEY, placement_id BIGINT NOT NULL,
                     status TEXT NOT NULL CHECK (status IN ('draft', 'submitted', 'approved', 'rejected')),
                     score SMALLINT CHECK (score BETWEEN 0 AND 100), submitted_at TIMESTAMPTZ, body TEXT);
CREATE TABLE report_section (report_id VARCHAR(16), section_no SMALLINT, title TEXT, text TEXT,
                             PRIMARY KEY (report_id, section_no));
CREATE TABLE attendance (attendance_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, student_id BIGINT NOT NULL,
                         inn VARCHAR(10), event_ts TIMESTAMPTZ NOT NULL, check_type TEXT, status TEXT NOT NULL);
CREATE TABLE user_session (session_id TEXT PRIMARY KEY, student_id BIGINT NOT NULL,
                           created_at TIMESTAMPTZ, expires_at TIMESTAMPTZ);

\i /tmp/demo/pg_relational.sql
INSERT INTO student (student_id, full_name, group_code, email, phone)
SELECT student_id, full_name, group_code, profile #>> '{contacts,email}', profile #>> '{contacts,phone}' FROM students;

CREATE TEMP TABLE attendance_stage (student_id BIGINT, year_month TEXT, event_ts TIMESTAMPTZ,
                                    enterprise_id TEXT, check_type TEXT, status TEXT);
\copy attendance_stage FROM '/tmp/demo/attendance.csv' CSV HEADER
INSERT INTO attendance (student_id, inn, event_ts, check_type, status)
SELECT a.student_id, (SELECT min(e.inn) FROM enterprise e WHERE 'ENT-' || left(e.inn, 4) = a.enterprise_id),
       a.event_ts, a.check_type, a.status
FROM attendance_stage a ORDER BY a.event_ts;

-- 3. Внешние ключи и индексы (после загрузки — так быстрее)
ALTER TABLE student             ADD FOREIGN KEY (group_code) REFERENCES study_group;
ALTER TABLE student_competence  ADD FOREIGN KEY (student_id) REFERENCES student, ADD FOREIGN KEY (code) REFERENCES competence;
ALTER TABLE enterprise_location ADD FOREIGN KEY (inn) REFERENCES enterprise;
ALTER TABLE mentor              ADD FOREIGN KEY (inn) REFERENCES enterprise;
ALTER TABLE enterprise_requirement ADD FOREIGN KEY (inn) REFERENCES enterprise, ADD FOREIGN KEY (code) REFERENCES competence;
ALTER TABLE placement           ADD FOREIGN KEY (student_id) REFERENCES student, ADD FOREIGN KEY (inn) REFERENCES enterprise,
                                ADD FOREIGN KEY (mentor_id) REFERENCES mentor;
ALTER TABLE report              ADD FOREIGN KEY (placement_id) REFERENCES placement;
ALTER TABLE report_section      ADD FOREIGN KEY (report_id) REFERENCES report;
ALTER TABLE attendance          ADD FOREIGN KEY (student_id) REFERENCES student, ADD FOREIGN KEY (inn) REFERENCES enterprise;
ALTER TABLE user_session        ADD FOREIGN KEY (student_id) REFERENCES student;
CREATE INDEX idx_report_status_date ON report (status, submitted_at DESC);
CREATE INDEX idx_attendance_student_ts ON attendance (student_id, event_ts DESC);
CREATE INDEX idx_placement_student ON placement (student_id);

-- 4. Учебная роль только для чтения (подключение обучающихся к демонстрационной базе)
DO $$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'demo_reader') THEN
    CREATE ROLE demo_reader LOGIN PASSWORD 'Demo_Read2027!';
  END IF;
END $$;
GRANT CONNECT ON DATABASE demo_db TO demo_reader;
GRANT USAGE ON SCHEMA public TO demo_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO demo_reader;
ANALYZE;
COMMENT ON DATABASE demo_db IS 'Демонстрационная база данных сквозного примера «Колледж: производственная практика»';
