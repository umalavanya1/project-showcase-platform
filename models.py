from datetime import datetime, timezone
from flask_bcrypt import Bcrypt
from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy
db = SQLAlchemy()
bcrypt = Bcrypt()


class User(db.Model, UserMixin):
    __tablename__ = 'users'

    user_id = db.Column(db.String(150), primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(50), nullable=False)
    department = db.Column(db.String(100), nullable=True)
    last_login = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))
    is_active = db.Column(db.Boolean, default=False, nullable=False)

    def __init__(self, user_id,name, email, password, role, department, **kwargs):
        self.user_id = user_id
        self.name = name
        self.email = email
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
        self.role = role
        self.department = department
        for key, value in kwargs.items():
            setattr(self, key, value)

    def get_id(self):
        return str(self.user_id)

    password_resets = db.relationship("PasswordReset", backref="user", foreign_keys="PasswordReset.user_id")
    audit_logs = db.relationship("Audit", backref="user", foreign_keys='Audit.updated_by')

    # Relationship: A faculty can review multiple projects
    projects_reviewed = db.relationship('Project', backref='reviewer', lazy=True, foreign_keys='Project.faculty_id')

    # Relationship: A student can have multiple projects
    projects_submitted = db.relationship('Project', backref='submitter', lazy=True, foreign_keys='Project.student_id')

class PasswordReset(db.Model):
    __tablename__ = 'passwordreset'
    passwordreset_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(255), db.ForeignKey('users.user_id'), nullable=False)
    token = db.Column(db.String(256), nullable=False, unique=True)
    expires_at = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))


class Category(db.Model):
    __tablename__ = 'category'
    category_id = db.Column(db.Integer, primary_key=True)
    category_name = db.Column(db.String(50), nullable=False)
    category_description = db.Column(db.String)

    projects = db.relationship("Project", backref="category", foreign_keys="Project.category_id")


class Audit(db.Model):
    __tablename__ = 'audit'
    record_id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.project_id'), nullable=False)
    status = db.Column(db.String(50), nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))
    updated_by = db.Column(db.String(255), db.ForeignKey('users.user_id'), nullable=False)
    reason = db.Column(db.Text)


# Faculty validation table
class Faculty(db.Model):
    __tablename__ = 'faculty'
    
    faculty_id = db.Column(db.String(255), primary_key=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    department = db.Column(db.String(100), nullable=False)
    is_active = db.Column(db.Boolean, default=True)

# Student validation table
class Student(db.Model):
    __tablename__ = 'students'
    
    student_id = db.Column(db.String(255), primary_key=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    department = db.Column(db.String(100), nullable=False)
    is_active = db.Column(db.Boolean, default=True)

# Projects table
class Project(db.Model):
    __tablename__ = 'projects'
    
    project_id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=False)
    student_id = db.Column(db.String(255), db.ForeignKey('users.user_id'), nullable=False)
    faculty_id = db.Column(db.String(255), db.ForeignKey('users.user_id'), nullable=True)
    department = db.Column(db.String(100), nullable=False)
    abstract = db.Column(db.Text, nullable = False)
    thumbnail = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(255), nullable=False, default="Pending Approval")
    project_type = db.Column(db.String(15), nullable=False)
    grade_points = db.Column(db.Float, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))
    category_id = db.Column(db.Integer, db.ForeignKey('category.category_id'), nullable=False)


class StudentProjectMapping(db.Model):
    __tablename__ = 'student_project_mapping'
        
    mapping_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(255), db.ForeignKey('students.student_id'), nullable=False)
    project_id = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))

    # Relationships for easy access
    student = db.relationship('Student', backref='project_assigned', lazy=True)


