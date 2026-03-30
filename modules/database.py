"""
database.py — SQLite connectivity + exception handling
"""

import sqlite3

class DatabaseError(Exception):
    pass

class Database:
    def __init__(self):
        self.conn = None

    def connect(self, host, user, password, database):
        try:
            # For SQLite, ignore host/user/password, use database as file path
            self.conn = sqlite3.connect(database, check_same_thread=False)
            self.conn.row_factory = sqlite3.Row  # Enable dictionary-like access
        except sqlite3.Error as e:
            raise DatabaseError(f"Connection failed: {e}")

    def disconnect(self):
        if self.conn:
            self.conn.close()

    def _run(self, query, params=(), fetch=False):
        try:
            cur = self.conn.cursor()
            cur.execute(query, params)
            if fetch:
                result = cur.fetchall()
                cur.close()
                return result
            self.conn.commit()
            lid = cur.lastrowid
            cur.close()
            return lid
        except sqlite3.Error as e:
            raise DatabaseError(f"Query error: {e}")

    def create_tables(self):
        self._run("""
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name       TEXT NOT NULL,
                email      TEXT UNIQUE NOT NULL,
                age        INTEGER,
                student_type TEXT DEFAULT 'regular'
            )""")
        self._run("""
            CREATE TABLE IF NOT EXISTS courses (
                course_id  INTEGER PRIMARY KEY AUTOINCREMENT,
                title      TEXT NOT NULL,
                duration   INTEGER,
                course_type TEXT DEFAULT 'free',
                fee        REAL DEFAULT 0
            )""")
        self._run("""
            CREATE TABLE IF NOT EXISTS progress (
                progress_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id  INTEGER,
                course_id   INTEGER,
                score       REAL DEFAULT 0,
                FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
                FOREIGN KEY (course_id)  REFERENCES courses(course_id)   ON DELETE CASCADE
            )""")
        
        # Insert sample data
        try:
            self._run("""
                INSERT OR IGNORE INTO students (name, email, age, student_type) VALUES
                ('Aarav Shah',  'aarav@example.com',  22, 'regular'),
                ('Priya Mehta', 'priya@example.com',  24, 'premium'),
                ('Rohan Verma', 'rohan@example.com',  21, 'regular')
            """)
            self._run("""
                INSERT OR IGNORE INTO courses (title, duration, course_type, fee) VALUES
                ('Python Basics',    12, 'free',  0),
                ('Data Structures',  20, 'paid',  3999),
                ('Web Development',  25, 'paid',  4999)
            """)
            self._run("""
                INSERT OR IGNORE INTO progress (student_id, course_id, score) VALUES
                (1, 1, 88), (2, 1, 72), (3, 2, 55),
                (1, 2, 91), (2, 3, 38)
            """)
        except DatabaseError:
            pass  # Ignore if insert fails (data already exists)

    # Students
    def add_student(self, name, email, age, stype="regular"):
        return self._run(
            "INSERT INTO students (name,email,age,student_type) VALUES (?,?,?,?)",
            (name, email, age, stype)
        )

    def get_students(self):
        return self._run("SELECT * FROM students", fetch=True)

    # Courses
    def add_course(self, title, duration, ctype, fee):
        return self._run(
            "INSERT INTO courses (title,duration,course_type,fee) VALUES (?,?,?,?)",
            (title, duration, ctype, fee)
        )

    def get_courses(self):
        return self._run("SELECT * FROM courses", fetch=True)

    # Progress
    def add_progress(self, student_id, course_id, score):
        return self._run(
            "INSERT INTO progress (student_id,course_id,score) VALUES (?,?,?)",
            (student_id, course_id, score)
        )

    def update_score(self, student_id, course_id, score):
        self._run(
            "UPDATE progress SET score=? WHERE student_id=? AND course_id=?",
            (score, student_id, course_id)
        )

    def get_all_progress(self):
        return self._run("""
            SELECT s.name AS student, c.title AS course, p.score
            FROM   progress p
            JOIN   students s ON p.student_id = s.student_id
            JOIN   courses  c ON p.course_id  = c.course_id
        """, fetch=True)
