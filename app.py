from flask import Flask, request, render_template, redirect, url_for
import mysql.connector
from flask_login import (
    LoginManager, UserMixin, login_user, login_required, logout_user, current_user
)
import secrets
from datetime import datetime

app = Flask(__name__)
app.secret_key = "supersecretkey"

login_manager = LoginManager(app)
login_manager.login_view = "login"

class User(UserMixin):
    def __init__(self, id, role):
        self.id = id
        self.role = role


db = mysql.connector.connect(
    host="localhost",
    port=3307,
    user="root",
    password="",
    database="psychology_counselling_application",
    buffered=True  # ← THIS FIXES THE MYSQL ERROR
)
cursor = db.cursor(dictionary=True)

@login_manager.user_loader
def load_user(user_id):
    cursor.execute("SELECT id, role FROM users WHERE id = %s", (user_id,))
    row = cursor.fetchone()
    if row:
        return User(row["id"], row["role"])
    return None

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        cursor.execute("SELECT id, role, password FROM users WHERE username = %s", (username,))
        user_row = cursor.fetchone()
        if user_row and user_row["password"] == password:
            user = User(user_row["id"], user_row["role"])
            login_user(user)
            if user.role == "admin":
                return redirect(url_for("admin_dashboard"))
            else:
                return redirect(url_for("jp_dashboard"))
        else:
            return "Invalid username or password"
    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))

# =====================================================
# ADMIN ROUTES
# =====================================================
@app.route("/admin/student/register")
@login_required
def admin_student_register_form():
    if current_user.role != "admin":
        return "Unauthorized", 403
    return render_template("admin_student_register.html")

@app.route("/admin/add_student", methods=["POST"])
@login_required
def admin_add_student():
    if current_user.role != "admin":
        return "Unauthorized", 403

    student_name = request.form["student_name"]
    age = request.form["age"]
    gender = request.form["gender"]

    query = "INSERT INTO student(student_name, age, gender, jp_id) VALUES (%s, %s, %s, NULL)"
    cursor.execute(query, (student_name, age, gender))
    db.commit()
    return redirect(url_for("admin_dashboard"))

@app.route("/admin_dashboard")
@login_required
def admin_dashboard():
    if current_user.role != "admin":
        return "Unauthorized", 403

    cursor.execute("""
        SELECT s.*, u.username AS jp_name
        FROM student s
        LEFT JOIN users u ON s.jp_id = u.id
        WHERE s.jp_id IS NULL
        ORDER BY s.student_name
    """)
    unassigned = cursor.fetchall()

    cursor.execute("SELECT id, username FROM users WHERE role = 'jp'")
    jps = cursor.fetchall()

    return render_template("admin_dashboard.html", students=unassigned, jps=jps)

@app.route("/assign_jp", methods=["POST"])
@login_required
def assign_jp():
    if current_user.role != "admin":
        return "Unauthorized", 403

    student_id = request.form["student_id"]
    jp_id = request.form["jp_id"]

    cursor.execute("UPDATE student SET jp_id = %s WHERE student_id = %s", (jp_id, student_id))
    db.commit()
    return redirect(url_for("admin_dashboard"))

# =====================================================
# JP DASHBOARD & STUDENT DETAIL (WITH ACTION BUTTONS)
# =====================================================
@app.route("/jp_dashboard")
@login_required
def jp_dashboard():
    if current_user.role != "jp":
        return "Unauthorized", 403

    cursor.execute("""
        SELECT 
            s.student_id, s.student_name, s.age, s.gender,
            COUNT(DISTINCT im.issue_id) AS issue_count,
            COUNT(DISTINCT cs.session_id) AS session_count
        FROM student s
        LEFT JOIN issue_module im ON s.student_id = im.student_id
        LEFT JOIN counselling_session cs ON im.issue_id = cs.issue_id
        WHERE s.jp_id = %s
        GROUP BY s.student_id, s.student_name, s.age, s.gender
        ORDER BY s.student_name
    """, (current_user.id,))
    students = cursor.fetchall()
    return render_template("jp_dashboard.html", students=students)

@app.route("/jp/student/<int:student_id>")
@login_required
def jp_student(student_id):
    if current_user.role != "jp":
        return "Unauthorized", 403

    cursor.execute("SELECT * FROM student WHERE student_id = %s AND jp_id = %s", (student_id, current_user.id))
    student = cursor.fetchone()
    if not student:
        return "Student not assigned to you", 403

    cursor.execute("SELECT * FROM student_background WHERE student_id = %s", (student_id,))
    background = cursor.fetchone()

    cursor.execute("SELECT * FROM student_history WHERE student_id = %s", (student_id,))
    history = cursor.fetchone()

    cursor.execute("SELECT * FROM issue_module WHERE student_id = %s ORDER BY issue_date DESC", (student_id,))
    issues = cursor.fetchall()

    cursor.execute("""
        SELECT cs.*, im.issue_name, im.issue_type, im.case_id
        FROM counselling_session cs
        JOIN issue_module im ON cs.issue_id = im.issue_id
        WHERE im.student_id = %s
        ORDER BY cs.session_date DESC, cs.session_no
    """, (student_id,))
    sessions = cursor.fetchall()

    return render_template("student_detail.html", student=student, background=background, 
                         history=history, issues=issues, sessions=sessions, student_id=student_id)

# =====================================================
# JP DATA ENTRY ROUTES
# =====================================================
@app.route("/student/background/<int:student_id>")
@login_required
def student_background_form(student_id):
    if current_user.role != "jp":
        return "Unauthorized", 403
    cursor.execute("SELECT * FROM student WHERE student_id = %s AND jp_id = %s", (student_id, current_user.id))
    student = cursor.fetchone()
    if not student:
        return "Student not assigned to you", 403
    return render_template("student_background.html", student_id=student_id, student=student)

@app.route("/add_student_background", methods=["POST"])
@login_required
def add_student_background():
    if current_user.role != "jp":
        return "Unauthorized", 403

    student_id = request.form["student_id"]
    cursor.execute("SELECT * FROM student WHERE student_id = %s AND jp_id = %s", (student_id, current_user.id))
    if not cursor.fetchone():
        return "Student not assigned to you", 403

    parent_name = request.form["parent_name"]
    occupation = request.form["occupation"]
    financial_status = request.form["financial_status"]
    no_of_siblings = request.form["no_of_siblings"]

    cursor.execute("""
        INSERT INTO student_background 
        (student_id, parent_name, occupation, financial_status, no_of_siblings) 
        VALUES (%s, %s, %s, %s, %s)
    """, (student_id, parent_name, occupation, financial_status, no_of_siblings))
    db.commit()
    return redirect(url_for("student_history_form", student_id=int(student_id)))

@app.route("/student/history/<int:student_id>")
@login_required
def student_history_form(student_id):
    if current_user.role != "jp":
        return "Unauthorized", 403
    cursor.execute("SELECT * FROM student WHERE student_id = %s AND jp_id = %s", (student_id, current_user.id))
    student = cursor.fetchone()
    if not student:
        return "Student not assigned to you", 403
    return render_template("student_history.html", student_id=student_id, student=student)

@app.route("/add_student_history", methods=["POST"])
@login_required
def add_student_history():
    if current_user.role != "jp":
        return "Unauthorized", 403

    student_id = request.form["student_id"]
    cursor.execute("SELECT * FROM student WHERE student_id = %s AND jp_id = %s", (student_id, current_user.id))
    if not cursor.fetchone():
        return "Student not assigned to you", 403

    medical_history = request.form["medical_history"]
    hosteller_dayscholar = request.form["hosteller_dayscholar"]
    screen_time = request.form["screen_time"]
    sleep_pattern = request.form["sleep_pattern"]
    jp_observation = request.form["jp_observation"]

    cursor.execute("""
        INSERT INTO student_history 
        (student_id, medical_history, hosteller_dayscholar, screen_time, sleep_pattern, jp_observation) 
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (student_id, medical_history, hosteller_dayscholar, screen_time, sleep_pattern, jp_observation))
    db.commit()
    return redirect(url_for("issue_form", student_id=int(student_id)))

@app.route("/student/issue/<int:student_id>")
@login_required
def issue_form(student_id):
    if current_user.role != "jp":
        return "Unauthorized", 403
    cursor.execute("SELECT * FROM student WHERE student_id = %s AND jp_id = %s", (student_id, current_user.id))
    student = cursor.fetchone()
    if not student:
        return "Student not assigned to you", 403
    return render_template("issue_form.html", student_id=student_id, student=student)

@app.route("/add_issue_module", methods=["POST"])
@login_required
def add_issue_module():
    if current_user.role != "jp":
        return "Unauthorized", 403

    student_id = request.form["student_id"]
    cursor.execute("SELECT * FROM student WHERE student_id = %s AND jp_id = %s", (student_id, current_user.id))
    if not cursor.fetchone():
        return "Student not assigned to you", 403

    issue_name = request.form["issue_name"]
    issue_type = request.form["issue_type"]
    issue_status = request.form["issue_status"]
    issue_date = datetime.strptime(request.form["issue_date"], "%Y-%m-%d").date()
    issue_description = request.form["issue_description"]
    case_id = secrets.token_hex(4)

    cursor.execute("""
        INSERT INTO issue_module 
        (student_id, issue_name, issue_type, issue_status, issue_date, case_id, issue_description) 
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (student_id, issue_name, issue_type, issue_status, issue_date, case_id, issue_description))
    db.commit()
    issue_id = cursor.lastrowid
    return redirect(url_for("counselling_session_form", issue_id=issue_id))

@app.route("/counselling/session/<int:issue_id>")
@login_required
def counselling_session_form(issue_id):
    if current_user.role != "jp":
        return "Unauthorized", 403
    cursor.execute("""
        SELECT im.*, s.student_name FROM issue_module im 
        JOIN student s ON im.student_id = s.student_id 
        WHERE im.issue_id = %s AND s.jp_id = %s
    """, (issue_id, current_user.id))
    issue = cursor.fetchone()
    if not issue:
        return "Issue not assigned to you", 403
    return render_template("counselling_session.html", issue_id=issue_id, issue=issue)

@app.route("/add_counselling_session", methods=["POST"])
@login_required
def add_counselling_session():
    if current_user.role != "jp":
        return "Unauthorized", 403

    issue_id = request.form["issue_id"]
    cursor.execute("""
        SELECT im.* FROM issue_module im 
        JOIN student s ON im.student_id = s.student_id 
        WHERE im.issue_id = %s AND s.jp_id = %s
    """, (issue_id, current_user.id))
    if not cursor.fetchone():
        return "Issue not assigned to you", 403

    session_no = request.form["session_no"]
    counselling_status = request.form["counselling_status"]
    analysis = request.form["analysis"]
    remarks = request.form["remarks"]
    session_date = datetime.strptime(request.form["session_date"], "%Y-%m-%d").date()

    cursor.execute("""
        INSERT INTO counselling_session 
        (issue_id, session_no, counselling_status, analysis, remarks, session_date) 
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (issue_id, session_no, counselling_status, analysis, remarks, session_date))
    db.commit()
    return redirect(url_for("jp_dashboard"))

if __name__ == "__main__":
    app.run(port=5001, debug=True, use_reloader=False)

