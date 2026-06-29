"""
Attendance Service
Face Attendance System

Handles attendance marking, duplicate prevention, cooldown management,
and attendance record queries.
"""
import logging
from datetime import datetime, date, time, timedelta
from models import db
from models.attendance import Attendance, UnknownFace
from models.user import User
from config import Config

logger = logging.getLogger(__name__)

# Cooldown tracker: {user_id: last_marked_timestamp}
_cooldown_tracker = {}


def mark_attendance(user_id, confidence_score=None):
    """
    Mark attendance for a recognized user.
    Returns (success, message).
    Prevents duplicate attendance for the same day and respects cooldown.
    """
    try:
        today = date.today()
        now = datetime.now()
        
        # Check cooldown
        if user_id in _cooldown_tracker:
            elapsed = (now - _cooldown_tracker[user_id]).total_seconds()
            if elapsed < Config.ATTENDANCE_COOLDOWN_SECONDS:
                remaining = int(Config.ATTENDANCE_COOLDOWN_SECONDS - elapsed)
                return False, f"Cooldown active. Try again in {remaining}s."
        
        # Check if already marked today
        existing = Attendance.query.filter_by(
            user_id=user_id, date=today
        ).first()
        
        if existing:
            # Update time_out if already marked
            existing.time_out = now.time()
            db.session.commit()
            _cooldown_tracker[user_id] = now
            return True, "Time-out updated."
        
        # Create new attendance record
        attendance = Attendance(
            user_id=user_id,
            date=today,
            time_in=now.time(),
            status='present',
            confidence_score=confidence_score
        )
        db.session.add(attendance)
        db.session.commit()
        
        # Update cooldown
        _cooldown_tracker[user_id] = now
        
        user = User.query.get(user_id)
        name = user.full_name if user else 'Unknown'
        logger.info(f"Attendance marked for {name} (ID: {user_id}) at {now.strftime('%H:%M:%S')}")
        return True, f"Attendance marked for {name}."
    
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error marking attendance: {str(e)}")
        return False, f"Error marking attendance: {str(e)}"


def log_unknown_face(image_path=None, confidence_score=None):
    """Log an unknown face detection."""
    try:
        unknown = UnknownFace(
            image_path=image_path,
            confidence_score=confidence_score
        )
        db.session.add(unknown)
        db.session.commit()
        return True
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error logging unknown face: {str(e)}")
        return False


def get_today_attendance():
    """Get all attendance records for today."""
    today = date.today()
    return Attendance.query.filter_by(date=today).order_by(Attendance.time_in.desc()).all()


def get_attendance_by_date_range(start_date, end_date, user_id=None, department=None, status=None):
    """Get attendance records with filters."""
    query = Attendance.query.join(User)
    
    if start_date:
        query = query.filter(Attendance.date >= start_date)
    if end_date:
        query = query.filter(Attendance.date <= end_date)
    if user_id:
        query = query.filter(Attendance.user_id == user_id)
    if department:
        query = query.filter(User.department == department)
    if status:
        query = query.filter(Attendance.status == status)
    
    return query.order_by(Attendance.date.desc(), Attendance.time_in.desc()).all()


def get_dashboard_stats():
    """Get statistics for the dashboard."""
    today = date.today()
    
    total_users = User.query.filter_by(status='active').count()
    today_present = Attendance.query.filter_by(date=today, status='present').count()
    today_absent = max(0, total_users - today_present)
    unknown_attempts = UnknownFace.query.filter(
        db.func.date(UnknownFace.detected_at) == today
    ).count()
    
    # Recent attendance
    recent_attendance = (
        Attendance.query
        .filter_by(date=today)
        .order_by(Attendance.time_in.desc())
        .limit(10)
        .all()
    )
    
    return {
        'total_users': total_users,
        'today_present': today_present,
        'today_absent': today_absent,
        'unknown_attempts': unknown_attempts,
        'recent_attendance': recent_attendance,
        'attendance_rate': round((today_present / total_users * 100), 1) if total_users > 0 else 0
    }


def get_weekly_data():
    """Get attendance data for the current week (Mon-Sun)."""
    today = date.today()
    start_of_week = today - timedelta(days=today.weekday())
    
    data = []
    for i in range(7):
        d = start_of_week + timedelta(days=i)
        count = Attendance.query.filter_by(date=d, status='present').count()
        data.append({
            'date': d.strftime('%a'),
            'count': count
        })
    
    return data


def get_monthly_data():
    """Get attendance data for the current month."""
    today = date.today()
    start_of_month = today.replace(day=1)
    
    data = []
    current = start_of_month
    while current <= today:
        count = Attendance.query.filter_by(date=current, status='present').count()
        data.append({
            'date': current.strftime('%d'),
            'count': count
        })
        current += timedelta(days=1)
    
    return data
