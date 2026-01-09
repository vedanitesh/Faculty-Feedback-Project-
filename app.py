from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3

app = Flask(__name__)
app.secret_key = "09052004"

# DB connection function
def get_db_connection():
    conn = sqlite3.connect('feedback.db')
    conn.row_factory = sqlite3.Row
    return conn

# Home route
@app.route('/')
def home():
    # Check if user is logged in and their role
    if 'role' in session:
        if session['role'] == 'admin':
            return redirect('/admin_dashboard')
        elif session['role'] == 'faculty':
            return redirect('/faculty_dashboard')
        elif session['role'] == 'student':
            return redirect('/student_dashboard')
    
    # If not logged in, show a home page with login options
    return render_template('home.html')

# Student registration
@app.route('/student_register', methods=['GET', 'POST'])
def student_register():
    if request.method == 'POST':
        student_id = request.form['student_id']
        name = request.form['name']
        email = request.form['email']
        department = request.form['department']
        password = generate_password_hash(request.form['password'])

        conn = get_db_connection()
        try:
            conn.execute(
                "INSERT INTO students (student_id, name, email, department, password) VALUES (?,?,?,?,?)",
                (student_id, name, email, department, password)
            )
            conn.commit()
            conn.close()
            return "Registration Successful! <a href='/'>Login Here</a>"
        except:
            conn.close()
            return "Student ID or Email already exists!"
    return render_template('student_register.html')

@app.route('/student_login', methods=['GET', 'POST'])
def student_login():
    if request.method == 'POST':
        student_id = request.form['student_id']
        password = request.form['password']

        conn = get_db_connection()
        student = conn.execute("SELECT * FROM students WHERE student_id=?", (student_id,)).fetchone()
        conn.close()

        if student and check_password_hash(student['password'], password):
            session['role'] = 'student'
            session['user_id'] = student['student_id']
            return redirect('/student_dashboard')
        else:
            return "Invalid Student ID or Password!"

    return render_template('login.html')



@app.route('/logout')
def logout():
    session.clear()
    return redirect('/student_login')

from datetime import datetime

@app.route('/student_dashboard')
def student_dashboard():
    if session.get('role') != 'student':
        return redirect('/student_login')

    conn = get_db_connection()
    faculty_list = conn.execute("SELECT * FROM faculty").fetchall()
    conn.close()
    return render_template('student_dashboard.html', faculty_list=faculty_list)

@app.route('/feedback/<int:faculty_id>', methods=['GET','POST'])
def feedback(faculty_id):
    if session.get('role') != 'student':
        return redirect('/student_login')

    student_id = session.get('user_id')
    current_month = datetime.now().strftime("%Y-%m")

    conn = get_db_connection()

    # Check if feedback already submitted this month
    already = conn.execute(
        "SELECT * FROM students_submitted WHERE student_id=? AND faculty_id=? AND submitted_date=?",
        (student_id, faculty_id, current_month)
    ).fetchone()

    if already:
        conn.close()
        return "You have already submitted feedback for this faculty this month!"

    faculty = conn.execute("SELECT * FROM faculty WHERE faculty_id=?", (faculty_id,)).fetchone()

    if request.method == 'POST':
        tc = request.form['teaching_clarity']
        sk = request.form['subject_knowledge']
        sc = request.form['syllabus_completion']
        pyq = request.form['pyq_discussion']
        comment = request.form['comment']

        # Insert feedback
        conn.execute(
            "INSERT INTO feedback (student_id, faculty_id, teaching_clarity, subject_knowledge, syllabus_completion, pyq_discussion, comment, date_submitted) VALUES (?,?,?,?,?,?,?,?)",
            (student_id, faculty_id, tc, sk, sc, pyq, comment, current_month)
        )
        # Mark submission
        conn.execute(
            "INSERT INTO students_submitted (student_id, faculty_id, submitted_date) VALUES (?,?,?)",
            (student_id, faculty_id, current_month)
        )
        conn.commit()
        conn.close()
        return "Feedback submitted successfully! <a href='/student_dashboard'>Back to Dashboard</a>"

    conn.close()
    return render_template('feedback_form.html', faculty_name=faculty['name'])

@app.route('/faculty_login', methods=['GET', 'POST'])
def faculty_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        conn = get_db_connection()
        faculty = conn.execute("SELECT * FROM faculty WHERE email=?", (email,)).fetchone()
        conn.close()

        if faculty and faculty['password'] == password:
            session['role'] = 'faculty'
            session['faculty_id'] = faculty['faculty_id']
            session['faculty_name'] = faculty['name']
            return redirect('/faculty_dashboard')
        else:
            return "Invalid Email or Password!"

    return render_template('faculty_login.html')

@app.route('/faculty_dashboard')
def faculty_dashboard():
    if session.get('role') != 'faculty':
        return redirect('/faculty_login')

    faculty_id = session['faculty_id']
    conn = get_db_connection()
    feedback_list = conn.execute("SELECT * FROM feedback WHERE faculty_id=?", (faculty_id,)).fetchall()

    # Calculate average ratings
    avg = conn.execute("""
        SELECT 
            AVG(teaching_clarity) AS avg_tc,
            AVG(subject_knowledge) AS avg_sk,
            AVG(syllabus_completion) AS avg_sc,
            AVG(pyq_discussion) AS avg_pyq
        FROM feedback WHERE faculty_id=?
    """, (faculty_id,)).fetchone()

    conn.close()
    return render_template('faculty_dashboard.html', feedback_list=feedback_list, avg=avg)

@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        # Hardcoded credentials
        if username == 'admin' and password == 'admin123':
            session['role'] = 'admin'
            return redirect('/admin_dashboard')
        else:
            return "Invalid Admin Credentials!"

    return render_template('admin_login.html')


@app.route('/admin_dashboard')
def admin_dashboard():
    if session.get('role') != 'admin':
        return redirect('/admin_login')

    conn = get_db_connection()
    faculty_list = conn.execute("SELECT * FROM faculty").fetchall()
    student_list = conn.execute("SELECT * FROM students").fetchall()
    feedback_list = conn.execute("SELECT * FROM feedback").fetchall()
    conn.close()

    return render_template('admin_dashboard.html', faculty_list=faculty_list, student_list=student_list, feedback_list=feedback_list)

# Add Faculty
@app.route('/add_faculty', methods=['GET','POST'])
def add_faculty():
    if session.get('role') != 'admin':
        return redirect('/admin_login')

    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        department = request.form['department']
        contact = request.form['contact']
        password = generate_password_hash(request.form['password'])

        conn = get_db_connection()
        conn.execute(
            "INSERT INTO faculty (name,email,department,password,contact_info) VALUES (?,?,?,?,?)",
            (name,email,department,password,contact)
        )
        conn.commit()
        conn.close()
        return redirect('/admin_dashboard')

    return render_template('add_faculty.html')

@app.route('/delete_faculty/<int:faculty_id>')
def delete_faculty(faculty_id):
    if session.get('role') != 'admin':
        return redirect('/admin_login')

    conn = get_db_connection()
    conn.execute("DELETE FROM faculty WHERE faculty_id=?", (faculty_id,))
    conn.commit()
    conn.close()
    return redirect('/admin_dashboard')

@app.route('/edit_faculty/<int:faculty_id>', methods=['GET','POST'])
def edit_faculty(faculty_id):
    if session.get('role') != 'admin':
        return redirect('/admin_login')

    conn = get_db_connection()
    faculty = conn.execute("SELECT * FROM faculty WHERE faculty_id=?", (faculty_id,)).fetchone()

    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        department = request.form['department']
        contact = request.form['contact']
        password = request.form['password']

        if password:  # If password field is filled, hash and update it
            password_hashed = generate_password_hash(password)
            conn.execute(
                "UPDATE faculty SET name=?, email=?, department=?, contact_info=?, password=? WHERE faculty_id=?",
                (name, email, department, contact, password_hashed, faculty_id)
            )
        else:
            conn.execute(
                "UPDATE faculty SET name=?, email=?, department=?, contact_info=? WHERE faculty_id=?",
                (name, email, department, contact, faculty_id)
            )

        conn.commit()
        conn.close()
        return redirect('/admin_dashboard')

    conn.close()
    return render_template('edit_faculty.html', faculty=faculty)


@app.route('/add_student', methods=['GET','POST'])
def add_student():
    if session.get('role') != 'admin':
        return redirect('/admin_login')

    if request.method == 'POST':
        student_id = request.form['student_id']
        name = request.form['name']
        email = request.form['email']
        department = request.form['department']
        password = generate_password_hash(request.form['password'])

        conn = get_db_connection()
        conn.execute(
            "INSERT INTO students (student_id, name, email, department, password) VALUES (?,?,?,?,?)",
            (student_id, name, email, department, password)
        )
        conn.commit()
        conn.close()
        return redirect('/admin_dashboard')

    return render_template('add_student.html')


@app.route('/edit_student/<string:student_id>', methods=['GET','POST'])
def edit_student(student_id):
    if session.get('role') != 'admin':
        return redirect('/admin_login')

    conn = get_db_connection()
    student = conn.execute("SELECT * FROM students WHERE student_id=?", (student_id,)).fetchone()

    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        department = request.form['department']
        password = request.form['password']

        if password:
            password_hashed = generate_password_hash(password)
            conn.execute(
                "UPDATE students SET name=?, email=?, department=?, password=? WHERE student_id=?",
                (name,email,department,password_hashed,student_id)
            )
        else:
            conn.execute(
                "UPDATE students SET name=?, email=?, department=? WHERE student_id=?",
                (name,email,department,student_id)
            )

        conn.commit()
        conn.close()
        return redirect('/admin_dashboard')

    conn.close()
    return render_template('edit_student.html', student=student)


@app.route('/delete_student/<string:student_id>')
def delete_student(student_id):
    if session.get('role') != 'admin':
        return redirect('/admin_login')

    conn = get_db_connection()
    conn.execute("DELETE FROM students WHERE student_id=?", (student_id,))
    conn.commit()
    conn.close()
    return redirect('/admin_dashboard')

@app.route('/average_feedback')
def average_feedback():
    if session.get('role') != 'admin':
        return redirect('/admin_login')

    conn = get_db_connection()
    averages = conn.execute("""
        SELECT faculty_id,
               AVG(teaching_clarity) as avg_teaching,
               AVG(subject_knowledge) as avg_subject,
               AVG(syllabus_completion) as avg_syllabus,
               AVG(pyq_discussion) as avg_pyq
        FROM feedback
        GROUP BY faculty_id
    """).fetchall()
    conn.close()

    return render_template('average_feedback.html', averages=averages)

if __name__ == '__main__':
    app.run(debug=True)
