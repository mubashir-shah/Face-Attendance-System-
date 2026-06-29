"""
Report Routes
Face Attendance System
"""
from datetime import date, datetime, timedelta
from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required
from models.user import User
from services.report_service import (
    get_daily_report, get_weekly_report, get_monthly_report,
    get_user_report, get_department_stats
)

report_bp = Blueprint('reports', __name__)


@report_bp.route('/reports')
@login_required
def index():
    """Reports overview page."""
    report_type = request.args.get('type', 'daily')
    report_date = request.args.get('date', '')
    user_id = request.args.get('user_id', '', type=str)
    
    today = date.today()
    
    # Parse date
    selected_date = today
    if report_date:
        try:
            selected_date = datetime.strptime(report_date, '%Y-%m-%d').date()
        except ValueError:
            selected_date = today
    
    # Get reports based on type
    daily = get_daily_report(selected_date)
    weekly = get_weekly_report()
    monthly = get_monthly_report()
    dept_stats = get_department_stats(selected_date)
    
    # Individual report
    individual_report = None
    if user_id:
        try:
            individual_report = get_user_report(int(user_id))
        except (ValueError, TypeError):
            pass
    
    # Get users for individual report dropdown
    users = User.query.filter_by(status='active').order_by(User.full_name).all()
    
    return render_template('reports.html',
                         report_type=report_type,
                         selected_date=selected_date,
                         daily=daily,
                         weekly=weekly,
                         monthly=monthly,
                         dept_stats=dept_stats,
                         individual_report=individual_report,
                         users=users,
                         user_id=user_id)


@report_bp.route('/reports/api/department-chart')
@login_required
def department_chart():
    """API endpoint for department attendance chart data."""
    report_date = request.args.get('date', '')
    
    if report_date:
        try:
            selected_date = datetime.strptime(report_date, '%Y-%m-%d').date()
        except ValueError:
            selected_date = date.today()
    else:
        selected_date = date.today()
    
    stats = get_department_stats(selected_date)
    
    return jsonify({
        'labels': [s['department'] for s in stats],
        'present': [s['present'] for s in stats],
        'absent': [s['absent'] for s in stats],
        'rates': [s['rate'] for s in stats]
    })


@report_bp.route('/reports/api/user-report/<int:user_id>')
@login_required
def user_report_api(user_id):
    """API endpoint for individual user report data."""
    start = request.args.get('start', '')
    end = request.args.get('end', '')
    
    start_date = None
    end_date = None
    if start:
        try:
            start_date = datetime.strptime(start, '%Y-%m-%d').date()
        except ValueError:
            pass
    if end:
        try:
            end_date = datetime.strptime(end, '%Y-%m-%d').date()
        except ValueError:
            pass
    
    report = get_user_report(user_id, start_date, end_date)
    
    if not report:
        return jsonify({'error': 'User not found'}), 404
    
    return jsonify({
        'user_name': report['user'].full_name,
        'user_code': report['user'].user_code,
        'total_days': report['total_days'],
        'present_days': report['present_days'],
        'absent_days': report['absent_days'],
        'percentage': report['attendance_percentage'],
        'records': [{
            'date': r.date.strftime('%Y-%m-%d'),
            'time_in': r.time_in.strftime('%H:%M:%S') if r.time_in else '',
            'time_out': r.time_out.strftime('%H:%M:%S') if r.time_out else '',
            'status': r.status,
            'confidence': f"{r.confidence_score:.1%}" if r.confidence_score else ''
        } for r in report['records']]
    })


@report_bp.route('/settings')
@login_required
def settings():
    """Settings and privacy page."""
    from models.attendance import UnknownFace
    unknown_count = UnknownFace.query.count()
    user_count = User.query.count()
    return render_template('settings.html', unknown_count=unknown_count, user_count=user_count)
