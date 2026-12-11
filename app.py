from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
import os
from werkzeug.utils import secure_filename
import pytesseract
from PIL import Image
import re

# ------------------------
# Configuration
# ------------------------
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf'}

app = Flask(__name__)
app.secret_key = 'secret123'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Create upload folder if not exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ------------------------
# Database connection
# ------------------------
def get_db_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",  # change this if your MySQL has a password
        database="student_management"
    )
    return conn

# ------------------------
# Helper Functions
# ------------------------
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def ocr_check(file_path, field_value):
    try:
        text = pytesseract.image_to_string(Image.open(file_path))
        text = re.sub(r'\s+', '', text.lower())
        field_value = re.sub(r'\s+', '', str(field_value).lower())
        return field_value in text
    except Exception as e:
        print("OCR Error:", e)
        return False

# ------------------------
# ROUTES
# ------------------------
@app.route('/')
def home_redirect():
    return redirect(url_for('dashboard'))

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/home')
def home():
    conn = get_db_connection()
    c = conn.cursor(dictionary=True)
    c.execute("SELECT student_id, name, department, cgpa, year FROM students_appraisal")
    students = c.fetchall()
    conn.close()
    return render_template('home.html', students=students)

@app.route('/profile')
def profile():
    conn = get_db_connection()
    c = conn.cursor(dictionary=True)
    c.execute("SELECT * FROM students_appraisal")
    students = c.fetchall()
    conn.close()
    return render_template('profile.html', students=students)

@app.route('/basic_details', methods=['GET', 'POST'])
def basic_details():
    if request.method == 'POST':
        student_id = request.form['student_id']
        name = request.form['name']
        department = request.form['department']
        year = request.form['year']
        cgpa = request.form['cgpa']

        conn = get_db_connection()
        c = conn.cursor()
        c.execute("""
            INSERT INTO students_appraisal 
            (student_id, name, department, year, cgpa, projects, disciplinary, placements,
             extra_curricular, co_curricular, attendance, soft_skills, volunteering, awards, research,
             certifications, competitions, class_participation, learning_improvement, digital_learning)
            VALUES (%s, %s, %s, %s, %s, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)
        """, (student_id, name, department, year, cgpa))
        conn.commit()
        conn.close()

        flash("✅ Student appraisal details saved successfully!")
        return redirect(url_for('basic_details'))

    conn = get_db_connection()
    c = conn.cursor(dictionary=True)
    c.execute("SELECT * FROM students_appraisal")
    students = c.fetchall()
    conn.close()
    return render_template('basic_details.html', students=students)

@app.route('/upload_certificate/<student_id>', methods=['POST'])
def upload_certificate(student_id):
    file = request.files['certificate']
    field_value = request.form.get('field_value', '')

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)

        match = ocr_check(file_path, field_value)
        total_marks = 10 if match else 5
        deductions = None if match else f"Mismatch in {field_value}"

        conn = get_db_connection()
        c = conn.cursor()
        c.execute("INSERT INTO uploads (student_id, filename, file_type) VALUES (%s, %s, %s)",
                  (student_id, filename, 'certificate'))
        c.execute("INSERT INTO marks (student_id, total_marks, deductions) VALUES (%s, %s, %s)",
                  (student_id, total_marks, deductions))
        conn.commit()
        conn.close()
        flash("✅ Certificate uploaded successfully!")
    else:
        flash("⚠️ Invalid file type! Please upload PNG, JPG, JPEG, or PDF.")

    return redirect(url_for('profile'))

@app.route('/admin')
def admin():
    conn = get_db_connection()
    c = conn.cursor(dictionary=True)
    c.execute('''
        SELECT s.student_id, s.name, s.department, m.total_marks, m.deductions
        FROM students_appraisal s
        LEFT JOIN marks m ON s.student_id = m.student_id
    ''')
    data = c.fetchall()
    conn.close()
    return render_template('admin.html', data=data)

# ------------------------
# Additional Pages Routes
# ------------------------
@app.route('/academic')
def academic():
    return render_template('academic.html')

@app.route('/cgpa')
def cgpa():
    return render_template('cgpa.html')

@app.route('/coding')
def coding():
    return render_template('coding.html')

@app.route('/projects')
def projects():
    return render_template('projects.html')

@app.route('/hackathon')
def hackathon():
    return render_template('hackathon.html')

@app.route('/workshop')
def workshop():
    return render_template('workshop_seminar.html')

@app.route('/online_course')
def online_course():
    return render_template('online_course.html')

@app.route('/certification')
def certification():
    return render_template('certification.html')

@app.route('/internship')
def internship():
    return render_template('internship.html')

@app.route('/publication')
def publication():
    return render_template('publications.html')

@app.route('/nonacademic')
def nonacademic():
    return render_template('nonacademic.html')

@app.route('/career_path')
def career_path():
    return render_template('career_path.html')

@app.route('/logout')
def logout():
    flash("You have been logged out.")
    return redirect(url_for('home_redirect'))

# ------------------------
# Run Flask App
# ------------------------
if __name__ == '__main__':
    app.run(debug=True)
