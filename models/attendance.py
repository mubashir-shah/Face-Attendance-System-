"""
Attendance & Unknown Face Models
Face Attendance System
"""
from datetime import datetime
from models import db


class Attendance(db.Model):
    """Attendance record model."""
    __tablename__ = 'attendance'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    date = db.Column(db.Date, nullable=False, index=True)
    time_in = db.Column(db.Time, nullable=False)
    time_out = db.Column(db.Time, nullable=True)
    status = db.Column(db.String(20), default='present')  # present / absent / late
    confidence_score = db.Column(db.Float, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Prevent duplicate attendance for the same user on the same day
    __table_args__ = (
        db.UniqueConstraint('user_id', 'date', name='unique_user_date'),
    )
    
    def __repr__(self):
        return f'<Attendance {self.user_id} on {self.date}>'


class UnknownFace(db.Model):
    """Unknown face detection log."""
    __tablename__ = 'unknown_faces'
    
    id = db.Column(db.Integer, primary_key=True)
    image_path = db.Column(db.String(500), nullable=True)
    detected_at = db.Column(db.DateTime, default=datetime.utcnow)
    confidence_score = db.Column(db.Float, nullable=True)
    
    def __repr__(self):
        return f'<UnknownFace detected at {self.detected_at}>'
