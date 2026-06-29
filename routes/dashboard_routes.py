"""
Dashboard Routes
Face Attendance System
"""
from flask import Blueprint, render_template, jsonify
from flask_login import login_required
from services.attendance_service import get_dashboard_stats, get_weekly_data, get_monthly_data

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
@login_required
def index():
    """Main dashboard page with overview statistics."""
    stats = get_dashboard_stats()
    return render_template('dashboard.html', stats=stats)


@dashboard_bp.route('/api/weekly-chart')
@login_required
def weekly_chart_data():
    """API endpoint for weekly attendance chart data."""
    data = get_weekly_data()
    return jsonify({
        'labels': [d['date'] for d in data],
        'values': [d['count'] for d in data]
    })


@dashboard_bp.route('/api/monthly-chart')
@login_required
def monthly_chart_data():
    """API endpoint for monthly attendance chart data."""
    data = get_monthly_data()
    return jsonify({
        'labels': [d['date'] for d in data],
        'values': [d['count'] for d in data]
    })
