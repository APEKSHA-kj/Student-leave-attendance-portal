
import os
from pathlib import Path
from datetime import date, timedelta

import mysql.connector
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

conn = mysql.connector.connect(
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "3306")),
    user=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", ""),
    database=os.getenv("DB_NAME", "attendance_portal")
)

cursor = conn.cursor()

try:
    # Create demo student
    cursor.execute("""
        INSERT INTO users (name, email, password_hash, role)
        VALUES (%s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
        name = VALUES(name),
        password_hash = VALUES(password_hash),
        role = VALUES(role)
    """, (
        "Demo Student",
        "student@example.com",
        generate_password_hash("Student@123"),
        "student"
    ))

    # Create demo faculty
    cursor.execute("""
        INSERT INTO users (name, email, password_hash, role)
        VALUES (%s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
        name = VALUES(name),
        password_hash = VALUES(password_hash),
        role = VALUES(role)
    """, (
        "Demo Faculty",
        "faculty@example.com",
        generate_password_hash("Faculty@123"),
        "faculty"
    ))

    conn.commit()

    # Get user IDs
    cursor.execute(
        "SELECT id FROM users WHERE email = %s",
        ("student@example.com",)
    )
    student_id = cursor.fetchone()[0]

    cursor.execute(
        "SELECT id FROM users WHERE email = %s",
        ("faculty@example.com",)
    )
    faculty_id = cursor.fetchone()[0]

    # Create a sample course
    cursor.execute("""
        INSERT INTO courses (course_code, course_name, faculty_id)
        VALUES (%s, %s, %s)
        ON DUPLICATE KEY UPDATE
        course_name = VALUES(course_name),
        faculty_id = VALUES(faculty_id)
    """, ("CS101", "Database Management Systems", faculty_id))

    conn.commit()

    cursor.execute(
        "SELECT id FROM courses WHERE course_code = %s",
        ("CS101",)
    )
    course_id = cursor.fetchone()[0]

    # Create sample attendance for 10 days
    statuses = [
        "present", "present", "absent", "present", "present",
        "present", "absent", "present", "present", "present"
    ]

    start_date = date(2026, 12, 1)

    for i, status in enumerate(statuses):
        class_date = start_date + timedelta(days=i)

        cursor.execute("""
            INSERT IGNORE INTO attendance
            (student_id, course_id, class_date, status)
            VALUES (%s, %s, %s, %s)
        """, (student_id, course_id, class_date, status))

    conn.commit()

    print("Sample data created successfully!")
    print("Student ID:", student_id)
    print("Faculty ID:", faculty_id)
    print("Course ID:", course_id)

except Exception:
    conn.rollback()
    raise

finally:
    cursor.close()
    conn.close()
