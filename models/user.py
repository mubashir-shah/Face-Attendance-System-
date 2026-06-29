"""
User Model (Students/Employees)
Face Attendance System
"""
from datetime import datetime
from models import db


class User(db.Model):
    """Registered user model for face recognition."""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(150), nullable=False)
    user_code = db.Column(db.String(50), unique=True, nullable=False, index=True)  # Roll number / Employee ID
    department = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(20), nullable=True)
    class_or_designation = db.Column(db.String(100), nullable=True)
    status = db.Column(db.String(20), default='active')  # active / inactive
    image_path = db.Column(db.String(500), nullable=True)
    face_encoding = db.Column(db.PickleType, nullable=True)  # Stored as pickled numpy array
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship to attendance records
    attendances = db.relationship('Attendance', backref='user', lazy=True, cascade='all, delete-orphan')
    
    @property
    def is_active(self):
        return self.status == 'active'
    
    @property
    def has_face_data(self):
        return self.face_encoding is not None
    
    def __repr__(self):
        return f'<User {self.full_name} ({self.user_code})>'
