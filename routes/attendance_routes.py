"""
Attendance Routes
Face Attendance System

Handles the live camera feed, attendance marking, attendance records viewing,
and CSV/PDF export.
"""
import cv2
import time
import logging
from datetime import date, datetime
from flask import Blueprint, render_template, Response, request, jsonify, flash, send_file
from flask_login import login_required
from models import db
from models.user import User
from models.attendance import Attendance, UnknownFace
from services.face_service import face_service
from services.attendance_service import (
    mark_attendance, log_unknown_face, get_attendance_by_date_range
)
from utils.export_utils import export_attendance_csv, export_attendance_pdf

logger = logging.getLogger(__name__)
attendance_bp = Blueprint('attendance', __name__)

# Global camera state
_camera = None
_camera_active = False
_last_unknown_save = 0  # Timestamp for throttling unknown face saves


def get_camera():
    """Get or create camera instance."""
    global _camera
    if _camera is None or not _camera.isOpened():
        _camera = cv2.VideoCapture(0)
        _camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        _camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        _camera.set(cv2.CAP_PROP_FPS, 30)
    return _camera


def release_camera():
    """Release the camera."""
    global _camera, _camera_active
    if _camera is not None:
        _camera.release()
        _camera = None
    _camera_active = False


def generate_frames(app):
    """Generator for MJPEG video stream with face recognition."""
    global _camera_active, _last_unknown_save
    _camera_active = True
    frame_count = 0
    
    # Load known faces if not loaded
    with app.app_context():
        if not face_service._loaded:
            users = User.query.filter_by(status='active').all()
            face_service.load_known_faces(users)
    
    camera = get_camera()
    
    while _camera_active:
        success, frame = camera.read()
        if not success:
            break
        
        frame_count += 1
        
        # Process every 3rd frame for performance
        if frame_count % 3 == 0:
            results = face_service.recognize_faces_in_frame(frame)
            
            with app.app_context():
                for result in results:
                    if result['user_id'] is not None:
                        # Recognized face — mark attendance
                        mark_attendance(result['user_id'], result['confidence'])
                    else:
                        # Unknown face — log it (throttled to once per 10 seconds)
                        now = time.time()
                        if now - _last_unknown_save > 10:
                            img_path, saved = face_service.save_unknown_face(
                                frame, result['location']
                            )
                            if saved:
                                log_unknown_face(img_path, result['confidence'])
                                _last_unknown_save = now
            
            # Draw bounding boxes and labels
            frame = face_service.draw_results_on_frame(frame, results)
        
        # Add timestamp overlay
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        cv2.putText(frame, timestamp, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Encode frame as JPEG
        ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
        if not ret:
            continue
        
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
    
    release_camera()


@attendance_bp.route('/camera')
@login_required
def camera():
    """Face attendance camera page."""
    return render_template('camera.html')


@attendance_bp.route('/video-feed')
@login_required
def video_feed():
    """MJPEG video stream endpoint."""
    from flask import current_app
    app = current_app._get_current_object()
    return Response(
        generate_frames(app),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )


@attendance_bp.route('/camera/start', methods=['POST'])
@login_required
def start_camera():
    """Start the camera."""
    global _camera_active
    _camera_active = True
    return jsonify({'status': 'started'})


@attendance_bp.route('/camera/stop', methods=['POST'])
@login_required
def stop_camera():
    """Stop the camera."""
    release_camera()
    return jsonify({'status': 'stopped'})


@attendance_bp.route('/records')
@login_required
def records():
    """View attendance records with filters."""
    # Get filter parameters
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    search = request.args.get('search', '').strip()
    department = request.args.get('department', '').strip()
    status = request.args.get('status', '').strip()
    page = request.args.get('page', 1, type=int)
    per_page = 15
    
    # Parse dates
    start_date = None
    end_date = None
    if date_from:
        try:
            start_date = datetime.strptime(date_from, '%Y-%m-%d').date()
        except ValueError:
            pass
    if date_to:
        try:
            end_date = datetime.strptime(date_to, '%Y-%m-%d').date()
        except ValueError:
            pass
    
    # Default to today
    if not start_date and not end_date:
        start_date = date.today()
        end_date = date.today()
    
    # Build query
    query = Attendance.query.join(User)
    
    if start_date:
        query = query.filter(Attendance.date >= start_date)
    if end_date:
        query = query.filter(Attendance.date <= end_date)
    if search:
        query = query.filter(
            db.or_(
                User.full_name.ilike(f'%{search}%'),
                User.user_code.ilike(f'%{search}%')
            )
        )
    if department:
        query = query.filter(User.department == department)
    if status:
        query = query.filter(Attendance.status == status)
    
    attendance_records = query.order_by(
        Attendance.date.desc(), Attendance.time_in.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)
    
    # Get departments for filter
    departments = db.session.query(User.department).distinct().all()
    departments = [d[0] for d in departments]
    
    return render_template('attendance.html',
                         records=attendance_records,
                         departments=departments,
                         date_from=date_from or (start_date.strftime('%Y-%m-%d') if start_date else ''),
                         date_to=date_to or (end_date.strftime('%Y-%m-%d') if end_date else ''),
                         search=search,
                         department=department,
                         status=status)


@attendance_bp.route('/export/csv')
@login_required
def export_csv():
    """Export attendance records as CSV."""
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    
    start_date = None
    end_date = None
    if date_from:
        start_date = datetime.strptime(date_from, '%Y-%m-%d').date()
    if date_to:
        end_date = datetime.strptime(date_to, '%Y-%m-%d').date()
    
    records = get_attendance_by_date_range(start_date, end_date)
    output = export_attendance_csv(records)
    
    filename = f"attendance_{date_from or 'all'}_{date_to or 'all'}.csv"
    
    from io import BytesIO
    bytes_output = BytesIO(output.getvalue().encode('utf-8'))
    
    return send_file(
        bytes_output,
        mimetype='text/csv',
        as_attachment=True,
        download_name=filename
    )


@attendance_bp.route('/export/pdf')
@login_required
def export_pdf():
    """Export attendance records as PDF."""
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    
    start_date = None
    end_date = None
    if date_from:
        start_date = datetime.strptime(date_from, '%Y-%m-%d').date()
    if date_to:
        end_date = datetime.strptime(date_to, '%Y-%m-%d').date()
    
    records = get_attendance_by_date_range(start_date, end_date)
    
    title = f"Attendance Report ({date_from or 'All'} to {date_to or 'All'})"
    output = export_attendance_pdf(records, title)
    
    filename = f"attendance_{date_from or 'all'}_{date_to or 'all'}.pdf"
    
    return send_file(
        output,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=filename
    )


@attendance_bp.route('/today-summary')
@login_required
def today_summary():
    """API endpoint for today's attendance summary."""
    from services.attendance_service import get_dashboard_stats
    stats = get_dashboard_stats()
    return jsonify({
        'total_users': stats['total_users'],
        'present': stats['today_present'],
        'absent': stats['today_absent'],
        'unknown': stats['unknown_attempts'],
        'rate': stats['attendance_rate'],
        'recent': [{
            'name': r.user.full_name if r.user else 'N/A',
            'code': r.user.user_code if r.user else 'N/A',
            'time_in': r.time_in.strftime('%H:%M:%S') if r.time_in else '',
            'confidence': f"{r.confidence_score:.0%}" if r.confidence_score else ''
        } for r in stats['recent_attendance']]
    })
