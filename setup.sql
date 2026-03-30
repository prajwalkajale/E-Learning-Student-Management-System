-- Run this first:  mysql -u root -p < setup.sql

CREATE DATABASE IF NOT EXISTS elms_basic;
USE elms_basic;

CREATE TABLE IF NOT EXISTS students (
    student_id   INT PRIMARY KEY AUTO_INCREMENT,
    name         VARCHAR(100) NOT NULL,
    email        VARCHAR(150) UNIQUE NOT NULL,
    age          INT,
    student_type VARCHAR(20) DEFAULT 'regular'
);

CREATE TABLE IF NOT EXISTS courses (
    course_id   INT PRIMARY KEY AUTO_INCREMENT,
    title       VARCHAR(150) NOT NULL,
    duration    INT,
    course_type VARCHAR(20) DEFAULT 'free',
    fee         DECIMAL(8,2) DEFAULT 0
);

CREATE TABLE IF NOT EXISTS progress (
    progress_id INT PRIMARY KEY AUTO_INCREMENT,
    student_id  INT,
    course_id   INT,
    score       DECIMAL(5,2) DEFAULT 0,
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
    FOREIGN KEY (course_id)  REFERENCES courses(course_id)   ON DELETE CASCADE
);

-- Sample data
INSERT INTO students (name, email, age, student_type) VALUES
('Aarav Shah',  'aarav@example.com',  22, 'regular'),
('Priya Mehta', 'priya@example.com',  24, 'premium'),
('Rohan Verma', 'rohan@example.com',  21, 'regular');

INSERT INTO courses (title, duration, course_type, fee) VALUES
('Python Basics',    12, 'free',  0),
('Data Structures',  20, 'paid',  3999),
('Web Development',  25, 'paid',  4999);

INSERT INTO progress (student_id, course_id, score) VALUES
(1, 1, 88), (2, 1, 72), (3, 2, 55),
(1, 2, 91), (2, 3, 38);
