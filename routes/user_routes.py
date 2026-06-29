"""
User Management Routes
Face Attendance System
"""
import os
import uuid
import base64
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app
from flask_login import login_required
from models import db
from models.user import User
from services.face_service import face_service
from utils.validators import validate_registration_data
from utils.security import sanitize_filename
from config import Config

user_bp = Blueprint('users', __name__)


@user_bp.route('/register', methods=['GET', 'POST'])
@login_required
def register():
    """Register a new user with face data."""
    if request.method == 'POST':
        data = {
            'full_name': request.form.get('full_name', '').strip(),
            'user_code': request.form.get('user_code', '').strip(),
            'department': request.form.get('department', '').strip(),
            'email': request.form.get('email', '').strip(),
            'phone': request.form.get('phone', '').strip(),
            'class_or_designation': request.form.get('class_or_designation', '').strip(),
        }
        
        # Validate input
        is_valid, error_msg = validate_registration_data(data)
        if not is_valid:
            flash(error_msg, 'error')
            return render_template('register_user.html', data=data)
        
        # Handle face image
        face_encoding = None
        image_path = None
        
        # Check for webcam capture (base64 data)
        face_image_data = request.form.get('face_image_data', '')
        if face_image_data:
            try:
                # Decode base64 image
                image_data = face_image_data.split(',')[1] if ',' in face_image_data else face_image_data
                image_bytes = base64.b64decode(image_data)
                
                # Save image
                filename = f"{data['user_code']}_{uuid.uuid4().hex[:8]}.jpg"
                filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
                os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
                
                with open(filepath, 'wb') as f:
                    f.write(image_bytes)
                
                image_path = f"captured_faces/{filename}"
                
                # Encode face
                encoding, success, msg = face_service.encode_face_from_image(filepath)
                if success:
                    face_encoding = encoding
                else:
                    flash(msg, 'warning')
            except Exception as e:
                flash(f'Error processing captured image: {str(e)}', 'error')
        
        # Check for uploaded file
        elif 'face_image' in request.files:
            file = request.files['face_image']
            if file and file.filename:
                filename = f"{data['user_code']}_{uuid.uuid4().hex[:8]}.jpg"
                filename = sanitize_filename(filename)
                filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
                os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
                file.save(filepath)
                
                image_path = f"captured_faces/{filename}"
                
                # Encode face
                encoding, success, msg = face_service.encode_face_from_image(filepath)
                if success:
                    face_encoding = encoding
                else:
                    flash(msg, 'warning')
        
        # Create user
        user = User(
            full_name=data['full_name'],
            user_code=data['user_code'],
            department=data['department'],
            email=data['email'],
            phone=data['phone'],
            class_or_designation=data['class_or_designation'],
            status='active',
            image_path=image_path,
            face_encoding=face_encoding
        )
        
        try:
            db.session.add(user)
            db.session.commit()
            
            # Reload known faces
            users = User.query.filter_by(status='active').all()
            face_service.load_known_faces(users)
            
            if face_encoding:
                flash(f'{data["full_name"]} registered successfully with face data!', 'success')
            else:
                flash(f'{data["full_name"]} registered. Face data not captured — can be added later.', 'warning')
            
            return redirect(url_for('users.manage'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Error registering user: {str(e)}', 'error')
    
    return render_template('register_user.html', data={})


@user_bp.route('/manage')
@login_required
def manage():
    """View and manage all users."""
    search = request.args.get('search', '').strip()
    department = request.args.get('department', '').strip()
    status = request.args.get('status', '').strip()
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    query = User.query
    
    if search:
        query = query.filter(
            db.or_(
                User.full_name.ilike(f'%{search}%'),
                User.user_code.ilike(f'%{search}%'),
                User.email.ilike(f'%{search}%')
            )
        )
    if department:
        query = query.filter_by(department=department)
    if status:
        query = query.filter_by(status=status)
    
    users = query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # Get all departments for filter dropdown
    departments = db.session.query(User.department).distinct().all()
    departments = [d[0] for d in departments]
    
    return render_template('manage_users.html', users=users, departments=departments,
                         search=search, department=department, status=status)


@user_bp.route('/edit/<int:user_id>', methods=['GET', 'POST'])
@login_required
def edit(user_id):
    """Edit user details."""
    user = User.query.get_or_404(user_id)
    
    if request.method == 'POST':
        data = {
            'full_name': request.form.get('full_name', '').strip(),
            'user_code': request.form.get('user_code', '').strip(),
            'department': request.form.get('department', '').strip(),
            'email': request.form.get('email', '').strip(),
            'phone': request.form.get('phone', '').strip(),
            'class_or_designation': request.form.get('class_or_designation', '').strip(),
        }
        
        # Validate
        is_valid, error_msg = validate_registration_data(data, exclude_id=user_id)
        if not is_valid:
            flash(error_msg, 'error')
            return render_template('edit_user.html', user=user)
        
        # Update user
        user.full_name = data['full_name']
        user.user_code = data['user_code']
        user.department = data['department']
        user.email = data['email']
        user.phone = data['phone']
        user.class_or_designation = data['class_or_designation']
        
        # Handle new face image
        face_image_data = request.form.get('face_image_data', '')
        if face_image_data:
            try:
                image_data = face_image_data.split(',')[1] if ',' in face_image_data else face_image_data
                image_bytes = base64.b64decode(image_data)
                
                filename = f"{data['user_code']}_{uuid.uuid4().hex[:8]}.jpg"
                filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
                os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
                
                with open(filepath, 'wb') as f:
                    f.write(image_bytes)
                
                user.image_path = f"captured_faces/{filename}"
                encoding, success, msg = face_service.encode_face_from_image(filepath)
                if success:
                    user.face_encoding = encoding
                else:
                    flash(msg, 'warning')
            except Exception as e:
                flash(f'Error processing image: {str(e)}', 'error')
        
        elif 'face_image' in request.files:
            file = request.files['face_image']
            if file and file.filename:
                filename = f"{data['user_code']}_{uuid.uuid4().hex[:8]}.jpg"
                filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
                os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
                file.save(filepath)
                
                user.image_path = f"captured_faces/{filename}"
                encoding, success, msg = face_service.encode_face_from_image(filepath)
                if success:
                    user.face_encoding = encoding
                else:
                    flash(msg, 'warning')
        
        try:
            db.session.commit()
            users = User.query.filter_by(status='active').all()
            face_service.load_known_faces(users)
            flash(f'{user.full_name} updated successfully!', 'success')
            return redirect(url_for('users.manage'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating user: {str(e)}', 'error')
    
    return render_template('edit_user.html', user=user)


@user_bp.route('/delete/<int:user_id>', methods=['POST'])
@login_required
def delete(user_id):
    """Delete a user."""
    user = User.query.get_or_404(user_id)
    name = user.full_name
    
    try:
        # Delete associated face image
        if user.image_path:
            filepath = os.path.join(current_app.static_folder, user.image_path)
            if os.path.exists(filepath):
                os.remove(filepath)
        
        db.session.delete(user)
        db.session.commit()
        
        # Reload known faces
        users = User.query.filter_by(status='active').all()
        face_service.load_known_faces(users)
        
        flash(f'{name} has been deleted.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting user: {str(e)}', 'error')
    
    return redirect(url_for('users.manage'))


@user_bp.route('/toggle-status/<int:user_id>', methods=['POST'])
@login_required
def toggle_status(user_id):
    """Activate or deactivate a user."""
    user = User.query.get_or_404(user_id)
    user.status = 'inactive' if user.status == 'active' else 'active'
    
    try:
        db.session.commit()
        users = User.query.filter_by(status='active').all()
        face_service.load_known_faces(users)
        flash(f'{user.full_name} is now {user.status}.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error updating status: {str(e)}', 'error')
    
    return redirect(url_for('users.manage'))
