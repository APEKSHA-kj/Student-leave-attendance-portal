
import os
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv
from flask import Flask, jsonify, request, session, send_from_directory
from werkzeug.security import check_password_hash

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

load_dotenv(BASE_DIR / ".env")

app = Flask(__name__, static_folder=None)

app.secret_key = os.getenv("SECRET_KEY")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "attendance_portal")
}


# Database connection
def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)


# Serve frontend pages
@app.route("/")
def home():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/<path:filename>")
def frontend_files(filename):
    return send_from_directory(FRONTEND_DIR, filename)

# Get available courses
@app.route("/api/courses")
def get_courses():
    if session.get("role") != "student":
        return jsonify({"error": "Student access required"}), 403

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT id, course_code, course_name
            FROM courses
            ORDER BY course_code
        """)

        return jsonify(cursor.fetchall())

    finally:
        cursor.close()
        conn.close()


# Login API
@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Invalid request"}), 400

    email = data.get("email", "").strip()
    password = data.get("password", "")
    role = data.get("role", "")

    if not email or not password or role not in ["student", "faculty"]:
        return jsonify({"error": "Please provide valid login details"}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM users WHERE email = %s AND role = %s",
            (email, role)
        )

        user = cursor.fetchone()

        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["role"] = user["role"]
            session["name"] = user["name"]

            return jsonify({
                "message": "Login successful",
                "name": user["name"],
                "role": user["role"]
            })

        return jsonify({"error": "Invalid email or password"}), 401

    finally:
        cursor.close()
        conn.close()


# Check logged-in user
@app.route("/api/me")
def current_user():
    if "user_id" not in session:
        return jsonify({"error": "Please login"}), 401

    return jsonify({
        "id": session["user_id"],
        "name": session["name"],
        "role": session["role"]
    })


# Student attendance
@app.route("/api/attendance")
def attendance():
    if session.get("role") != "student":
        return jsonify({"error": "Student access required"}), 403

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                c.id AS course_id,
                c.course_code,
                c.course_name,
                COUNT(a.id) AS total_classes,
                COALESCE(SUM(
                    CASE WHEN a.status = 'present' THEN 1 ELSE 0 END
                ), 0) AS present_classes
            FROM courses c
            LEFT JOIN attendance a
                ON c.id = a.course_id
                AND a.student_id = %s
            GROUP BY c.id, c.course_code, c.course_name
        """, (session["user_id"],))

        records = cursor.fetchall()

        for record in records:
            total = record["total_classes"]
            present = record["present_classes"]

            record["percentage"] = (
                round((present / total) * 100, 2)
                if total else 0
            )

        return jsonify(records)

    finally:
        cursor.close()
        conn.close()


# Submit leave request
@app.route("/api/leave-requests", methods=["POST"])
def submit_leave():
    if session.get("role") != "student":
        return jsonify({"error": "Student access required"}), 403

    data = request.get_json() or {}

    course_id = data.get("course_id")
    from_date = data.get("from_date")
    to_date = data.get("to_date")
    reason = data.get("reason", "").strip()

    if not course_id or not from_date or not to_date or not reason:
        return jsonify({"error": "All fields are required"}), 400

    if from_date > to_date:
        return jsonify({"error": "Invalid date range"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO leave_requests
            (student_id, course_id, from_date, to_date, reason)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            session["user_id"],
            course_id,
            from_date,
            to_date,
            reason
        ))

        conn.commit()

        return jsonify({"message": "Leave request submitted"}), 201

    except mysql.connector.IntegrityError:
        conn.rollback()
        return jsonify({"error": "Invalid course or request details"}), 400

    finally:
        cursor.close()
        conn.close()


# Student leave history
@app.route("/api/leave-requests")
def my_leave_requests():
    if session.get("role") != "student":
        return jsonify({"error": "Student access required"}), 403

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                c.course_code,
                l.from_date,
                l.to_date,
                l.reason,
                l.status
            FROM leave_requests l
            JOIN courses c ON l.course_id = c.id
            WHERE l.student_id = %s
            ORDER BY l.created_at DESC
        """, (session["user_id"],))

        return jsonify(cursor.fetchall())

    finally:
        cursor.close()
        conn.close()


# Faculty: view leave requests
@app.route("/api/faculty/leave-requests")
def faculty_requests():
    if session.get("role") != "faculty":
        return jsonify({"error": "Faculty access required"}), 403

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                l.id,
                u.name AS student_name,
                c.course_name,
                l.from_date,
                l.to_date,
                l.reason,
                l.status
            FROM leave_requests l
            JOIN users u ON l.student_id = u.id
            JOIN courses c ON l.course_id = c.id
            ORDER BY l.created_at DESC
        """)

        return jsonify(cursor.fetchall())

    finally:
        cursor.close()
        conn.close()


# Faculty: approve or reject request
@app.route("/api/faculty/leave-requests/<int:request_id>", methods=["PATCH"])
def update_leave(request_id):
    if session.get("role") != "faculty":
        return jsonify({"error": "Faculty access required"}), 403

    data = request.get_json() or {}
    status = data.get("status")

    if status not in ["approved", "rejected"]:
        return jsonify({"error": "Invalid status"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            UPDATE leave_requests
            SET status = %s
            WHERE id = %s AND status = 'pending'
        """, (status, request_id))

        conn.commit()

        if cursor.rowcount == 0:
            return jsonify({"error": "Request not found or already processed"}), 404

        return jsonify({"message": "Leave request updated"})

    finally:
        cursor.close()
        conn.close()


# Logout
@app.route("/api/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out successfully"})


if __name__ == "__main__":
    if not app.secret_key:
        raise RuntimeError("SECRET_KEY is missing from the .env file")

    app.run(debug=True)
