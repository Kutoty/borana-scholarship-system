from flask import Flask, render_template, redirect, url_for, request, flash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Student, StudentUser
from config import Config
import os

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    #check both admin and student users
    user=User.query.get(int(user_id))
    if user:
        return user
    return StudentUser.query.get(int(user_id))

# Create database and folders
with app.app_context():
    os.makedirs('instance', exist_ok=True)
    db.create_all()
    print("✅ Database created successfully!")
# ====================== ROUTES ======================

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password, password):
            login_user(user)
            if user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password')
    return render_template('login.html')

@app.route('/dashboard')
@login_required
def dashboard():
    if isinstance(current_user, StudentUser):
        return redirect(url_for('student_dashboard'))
    # Admin goes to admin dashboard
    students = Student.query.all()
    return render_template('admin_dashboard.html', students=students)

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        return redirect(url_for('dashboard'))
    students = Student.query.all()
    return render_template('admin_dashboard.html', students=students)

@app.route('/apply', methods=['GET', 'POST'])
@login_required
def apply():
    if request.method == 'POST':
        new_application = Student(
            full_name=current_user.full_name if isinstance(current_user, StudentUser) else request.form.get('full_name'),
            kcpe_score=int(request.form.get('kcpe_score')),
            school=request.form.get('school'),
            phone=request.form.get('phone')
        )
        db.session.add(new_application)
        db.session.commit()

        # Link this application to the current student user
        if isinstance(current_user, StudentUser):
            current_user.application_id = new_application.id
            db.session.commit()

        flash('Application submitted successfully!')
        return redirect(url_for('student_dashboard'))
    
    return render_template('apply.html')
@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))
@app.route('/admin/approve/<int:student_id>')
@login_required
def approve_student(student_id):
    if current_user.role != 'admin':
        return redirect(url_for('dashboard'))
    
    student = Student.query.get_or_404(student_id)
    student.status = 'Approved'
    db.session.commit()
    flash(f'{student.full_name} has been Approved ✅')
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/reject/<int:student_id>')
@login_required
def reject_student(student_id):
    if current_user.role != 'admin':
        return redirect(url_for('dashboard'))
    
    student = Student.query.get_or_404(student_id)
    student.status = 'Rejected'
    db.session.commit()
    flash(f'{student.full_name} has been Rejected ❌')
    return redirect(url_for('admin_dashboard'))

# ====================== STUDENT PORTAL ======================

@app.route('/student/register', methods=['GET', 'POST'])
def student_register():
    if request.method == 'POST':
        email = request.form.get('email')
        if StudentUser.query.filter_by(email=email).first():
            flash('Email already registered!')
            return redirect(url_for('student_register'))
        
        new_user = StudentUser(
            full_name=request.form.get('full_name'),
            email=email,
            phone=request.form.get('phone'),
            school=request.form.get('school'),
            kcpe_score=int(request.form.get('kcpe_score')),
            password=generate_password_hash(request.form.get('password'))
        )
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful! Please login.')
        return redirect(url_for('student_login'))
    return render_template('student_register.html')


@app.route('/student/login', methods=['GET', 'POST'])
def student_login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = StudentUser.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password, password):
            login_user(user, remember=True)   # ← Added remember=True
            flash('Login successful! Welcome 👋')
            return redirect(url_for('student_dashboard'))
        else:
            flash('Invalid email or password', 'error')
    
    return render_template('student_login.html')

@app.route('/student/dashboard')
@login_required
def student_dashboard():
    if not isinstance(current_user, StudentUser):
        return redirect(url_for('dashboard'))
    
    application = Student.query.get(current_user.application_id) if current_user.application_id else None
    return render_template('student_dashboard.html', application=application)


@app.route('/student/logout')
@login_required
def student_logout():
    logout_user()
    return redirect(url_for('home'))

# ====================== PROGRESS REPORTING ======================

@app.route('/student/submit-progress', methods=['GET', 'POST'])
@login_required
def submit_progress():
    if not isinstance(current_user, StudentUser):
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        report = ProgressReport(
            student_id=current_user.application_id,
            term=request.form.get('term'),
            education_level=request.form.get('education_level'),
            result_slip=request.form.get('result_slip'),   # For now text, later file upload
            fees_paid=int(request.form.get('fees_paid', 0)),
            fees_due=int(request.form.get('fees_due', 0)),
            remarks=request.form.get('remarks')
        )
        db.session.add(report)
        db.session.commit()
        flash('Progress report submitted successfully!')
        return redirect(url_for('student_dashboard'))
    
    return render_template('submit_progress.html')


@app.route('/admin/progress/<int:student_id>')
@login_required
def view_progress(student_id):
    if current_user.role != 'admin':
        return redirect(url_for('dashboard'))
    
    reports = ProgressReport.query.filter_by(student_id=student_id).order_by(ProgressReport.submission_date.desc()).all()
    student = Student.query.get_or_404(student_id)
    return render_template('admin_progress.html', student=student, reports=reports)

if __name__ == '__main__':
    app.run(debug=True)