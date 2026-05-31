from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash
from datetime import datetime

db = SQLAlchemy()

# ====================== ADMIN USER ======================
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # admin, school, student

    @property
    def is_active(self):
        return True

    def get_id(self):
        return str(self.id)


# ====================== MAIN SCHOLARSHIP APPLICATION ======================
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(150), nullable=False)
    kcpe_score = db.Column(db.Integer)
    school = db.Column(db.String(100))
    status = db.Column(db.String(20), default="Pending")
    application_date = db.Column(db.DateTime, default=datetime.utcnow)
    phone = db.Column(db.String(20))
    documents = db.Column(db.String(500))


# ====================== STUDENT PORTAL USER ======================
class StudentUser(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    password = db.Column(db.String(120), nullable=False)
    school = db.Column(db.String(100))
    kcpe_score = db.Column(db.Integer)
    application_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=True)



class ProgressReport(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    term = db.Column(db.String(50))
    education_level = db.Column(db.String(100))
    result_slip = db.Column(db.String(200))
    fees_paid = db.Column(db.Integer, default=0)
    fees_due = db.Column(db.Integer, default=0)
    remarks = db.Column(db.Text)
    submission_date = db.Column(db.DateTime, default=datetime.utcnow)