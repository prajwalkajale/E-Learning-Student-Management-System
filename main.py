"""
main.py — E-Learning Student Progress Monitoring System
Menu-driven program connecting all modules.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modules.student   import Student, PremiumStudent
from modules.course    import FreeCourse, PaidCourse
from modules.database  import Database, DatabaseError
from modules.analytics import Analytics

# ── DB Config — edit before running ──────────────────────────────────────────
DB_HOST     = None  # Not used for SQLite
DB_USER     = None  # Not used for SQLite
DB_PASSWORD = None  # Not used for SQLite
DB_NAME     = "elms_basic.db"  # SQLite database file

db = Database()


# ── Input helpers ─────────────────────────────────────────────────────────────

def get_int(prompt, min_val=None, max_val=None):
    while True:
        try:
            val = int(input(prompt))
            if min_val is not None and val < min_val:
                print(f"  Must be at least {min_val}.")
                continue
            if max_val is not None and val > max_val:
                print(f"  Must be at most {max_val}.")
                continue
            return val
        except ValueError:
            print("  Please enter a valid number.")

def get_float(prompt):
    while True:
        try:
            val = float(input(prompt))
            if not (0 <= val <= 100):
                print("  Score must be between 0 and 100.")
                continue
            return val
        except ValueError:
            print("  Please enter a valid number.")

def get_str(prompt):
    while True:
        val = input(prompt).strip()
        if val:
            return val
        print("  This field cannot be empty.")

def pause():
    input("\n  Press Enter to continue...")


# ── Student Management ────────────────────────────────────────────────────────

def add_student():
    print("\n── Add Student ─────────────────────")
    name  = get_str("  Name  : ")
    email = get_str("  Email : ")
    age   = get_int("  Age   : ", 5, 100)
    print("  Type  : 1. Regular   2. Premium")
    stype = "premium" if input("  Choice: ").strip() == "2" else "regular"

    try:
        # Validate email via Student setter
        s = Student(0, name, email, age)
        s.set_email(email)

        sid = db.add_student(name, email, age, stype)
        print(f"\n  Student added! ID: {sid}")
        if stype == "premium":
            ps = PremiumStudent(sid, name, email, age)
            ps.display()
        else:
            Student(sid, name, email, age).display()
    except DatabaseError as e:
        print(f"  Error: {e}")
    except ValueError as e:
        print(f"  Validation error: {e}")
    pause()


def view_students():
    print("\n── All Students ────────────────────")
    try:
        rows = db.get_students()
        if not rows:
            print("  No students found.")
        else:
            print(f"  {'ID':<5} {'Name':<20} {'Email':<25} {'Age':<5} {'Type'}")
            print("  " + "-"*65)
            for r in rows:
                print(f"  {r['student_id']:<5} {r['name']:<20} {r['email']:<25} {r['age']:<5} {r['student_type']}")
            print(f"\n  Total: {len(rows)} student(s)")
    except DatabaseError as e:
        print(f"  Error: {e}")
    pause()


# ── Course Management ─────────────────────────────────────────────────────────

def add_course():
    print("\n── Add Course ──────────────────────")
    title    = get_str("  Title    : ")
    duration = get_int("  Duration (hrs): ", 1)
    print("  Type: 1. Free   2. Paid")
    choice = input("  Choice: ").strip()
    ctype  = "paid" if choice == "2" else "free"
    fee    = 0
    if ctype == "paid":
        try:
            fee = float(input("  Fee (Rs.): "))
        except ValueError:
            fee = 0

    try:
        cid = db.add_course(title, duration, ctype, fee)
        print(f"\n  Course added! ID: {cid}")
        # Show via OOP class
        if ctype == "free":
            FreeCourse(cid, title, duration).display()
        else:
            PaidCourse(cid, title, duration, fee).display()
    except DatabaseError as e:
        print(f"  Error: {e}")
    pause()


def view_courses():
    print("\n── All Courses ─────────────────────")
    try:
        rows = db.get_courses()
        if not rows:
            print("  No courses found.")
        else:
            print(f"  {'ID':<5} {'Title':<25} {'Hrs':<5} {'Type':<15} {'Fee'}")
            print("  " + "-"*60)
            for r in rows:
                print(f"  {r['course_id']:<5} {r['title']:<25} {r['duration']:<5} {r['course_type']:<15} Rs.{r['fee']}")
    except DatabaseError as e:
        print(f"  Error: {e}")
    pause()


# ── Progress ──────────────────────────────────────────────────────────────────

def add_progress():
    print("\n── Add / Update Score ──────────────")
    try:
        sid   = get_int("  Student ID : ", 1)
        cid   = get_int("  Course ID  : ", 1)
        score = get_float("  Score (0-100): ")
        db.add_progress(sid, cid, score)
        grade = Analytics.assign_grade(score)
        print(f"\n  Saved! Grade: {grade}  |  {'Pass' if score >= 40 else 'Fail'}")
    except DatabaseError:
        # Record exists — update instead
        try:
            db.update_score(sid, cid, score)
            print("  Score updated!")
        except DatabaseError as e:
            print(f"  Error: {e}")
    pause()


def view_report():
    print("\n── Progress Report ─────────────────")
    try:
        data = db.get_all_progress()
        if not data:
            print("  No progress data yet.")
            pause()
            return

        # pandas + lambda
        df = Analytics.build_report(data)
        print(df.to_string(index=False))

        # numpy stats
        scores = df["score"].astype(float).tolist()
        stats  = Analytics.get_stats(scores)
        print("\n  ── Statistics (numpy) ──────────────")
        for k, v in stats.items():
            print(f"  {k.title():<12}: {v}")

    except DatabaseError as e:
        print(f"  Error: {e}")
    pause()


# ── Main Menu ─────────────────────────────────────────────────────────────────

def main():
    print("Starting ELMS application...")
    try:
        print("Connecting to SQLite database...")
        db.connect(DB_HOST, DB_USER, DB_PASSWORD, DB_NAME)
        print("Connected, creating tables...")
        db.create_tables()
        print("  Connected to database.")
    except Exception as e:
        print(f"  Error: {type(e).__name__}: {e}")
        print("  Check database configuration in main.py")
        sys.exit(1)

    while True:
        print("\n╔══════════════════════════════════════╗")
        print("║  E-Learning Progress Monitor (Basic) ║")
        print("╠══════════════════════════════════════╣")
        print("║  1. Add Student                      ║")
        print("║  2. View Students                    ║")
        print("║  3. Add Course                       ║")
        print("║  4. View Courses                     ║")
        print("║  5. Add / Update Score               ║")
        print("║  6. View Progress Report             ║")
        print("║  7. Exit                             ║")
        print("╚══════════════════════════════════════╝")

        choice = input("  Choice: ").strip()

        if   choice == "1": add_student()
        elif choice == "2": view_students()
        elif choice == "3": add_course()
        elif choice == "4": view_courses()
        elif choice == "5": add_progress()
        elif choice == "6": view_report()
        elif choice == "7":
            db.disconnect()
            print("  Goodbye!")
            break
        else:
            print("  Invalid choice. Enter 1–7.")


if __name__ == "__main__":
    main()
