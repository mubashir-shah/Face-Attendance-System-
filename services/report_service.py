"""
Report Service
Face Attendance System

Generates daily, weekly, monthly reports, per-user analytics,
and attendance percentage calculations.
"""
from datetime import date, timedelta
from collections import defaultdict
from sqlalchemy import func
from models import db
from models.attendance import Attendance
from models.user import User


def get_daily_report(report_date=None):
    """Get daily attendance report."""
    if report_date is None:
        report_date = date.today()
    
    total_users = User.query.filter_by(status='active').count()
    present_records = Attendance.query.filter_by(date=report_date, status='present').all()
    present_count = len(present_records)
    absent_count = max(0, total_users - present_count)
    
    # Get present user IDs
    present_user_ids = [r.user_id for r in present_records]
    
    # Get absent users
    absent_users = User.query.filter(
        User.status == 'active',
        ~User.id.in_(present_user_ids) if present_user_ids else True
    ).all()
    
    return {
        'date': report_date,
        'total_users': total_users,
        'present_count': present_count,
        'absent_count': absent_count,
        'attendance_rate': round((present_count / total_users * 100), 1) if total_users > 0 else 0,
        'present_records': present_records,
        'absent_users': absent_users
    }


def get_weekly_report(start_date=None):
    """Get weekly attendance report."""
    if start_date is None:
        today = date.today()
        start_date = today - timedelta(days=today.weekday())
    
    end_date = start_date + timedelta(days=6)
    total_users = User.query.filter_by(status='active').count()
    
    daily_data = []
    for i in range(7):
        d = start_date + timedelta(days=i)
        present = Attendance.query.filter_by(date=d, status='present').count()
        daily_data.append({
            'date': d,
            'day_name': d.strftime('%A'),
            'present': present,
            'absent': max(0, total_users - present),
            'rate': round((present / total_users * 100), 1) if total_users > 0 else 0
        })
    
    total_present = sum(d['present'] for d in daily_data)
    working_days = 7
    avg_rate = round((total_present / (total_users * working_days) * 100), 1) if total_users > 0 else 0
    
    return {
        'start_date': start_date,
        'end_date': end_date,
        'total_users': total_users,
        'daily_data': daily_data,
        'average_rate': avg_rate
    }


def get_monthly_report(year=None, month=None):
    """Get monthly attendance report."""
    today = date.today()
    if year is None:
        year = today.year
    if month is None:
        month = today.month
    
    start_date = date(year, month, 1)
    if month == 12:
        end_date = date(year + 1, 1, 1) - timedelta(days=1)
    else:
        end_date = date(year, month + 1, 1) - timedelta(days=1)
    
    # Cap end_date to today if in current month
    if end_date > today:
        end_date = today
    
    total_users = User.query.filter_by(status='active').count()
    
    daily_data = []
    current = start_date
    while current <= end_date:
        present = Attendance.query.filter_by(date=current, status='present').count()
        daily_data.append({
            'date': current,
            'present': present,
            'absent': max(0, total_users - present),
            'rate': round((present / total_users * 100), 1) if total_users > 0 else 0
        })
        current += timedelta(days=1)
    
    total_present = sum(d['present'] for d in daily_data)
    num_days = len(daily_data)
    avg_rate = round((total_present / (total_users * num_days) * 100), 1) if (total_users > 0 and num_days > 0) else 0
    
    return {
        'year': year,
        'month': month,
        'start_date': start_date,
        'end_date': end_date,
        'total_users': total_users,
        'daily_data': daily_data,
        'average_rate': avg_rate,
        'total_present_days': total_present,
        'total_possible_days': total_users * num_days
    }


def get_user_report(user_id, start_date=None, end_date=None):
    """Get individual user attendance report."""
    user = User.query.get(user_id)
    if not user:
        return None
    
    if start_date is None:
        start_date = date.today().replace(day=1)
    if end_date is None:
        end_date = date.today()
    
    records = Attendance.query.filter(
        Attendance.user_id == user_id,
        Attendance.date >= start_date,
        Attendance.date <= end_date
    ).order_by(Attendance.date.desc()).all()
    
    total_days = (end_date - start_date).days + 1
    present_days = len(records)
    absent_days = max(0, total_days - present_days)
    attendance_percentage = round((present_days / total_days * 100), 1) if total_days > 0 else 0
    
    return {
        'user': user,
        'start_date': start_date,
        'end_date': end_date,
        'records': records,
        'total_days': total_days,
        'present_days': present_days,
        'absent_days': absent_days,
        'attendance_percentage': attendance_percentage
    }


def get_department_stats(report_date=None):
    """Get attendance statistics grouped by department."""
    if report_date is None:
        report_date = date.today()
    
    departments = db.session.query(User.department).filter_by(status='active').distinct().all()
    
    stats = []
    for (dept,) in departments:
        total = User.query.filter_by(department=dept, status='active').count()
        present = (
            Attendance.query
            .join(User)
            .filter(Attendance.date == report_date, User.department == dept, Attendance.status == 'present')
            .count()
        )
        stats.append({
            'department': dept,
            'total': total,
            'present': present,
            'absent': max(0, total - present),
            'rate': round((present / total * 100), 1) if total > 0 else 0
        })
    
    return stats
