"""
Input Validators
Face Attendance System
"""
import re
from models.user import User


def validate_email(email):
    """Validate email format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_phone(phone):
    """Validate phone number format (allows various formats)."""
    if not phone:
        return True  # Phone is optional
    pattern = r'^[\+]?[0-9\s\-\(\)]{7,20}$'
    return bool(re.match(pattern, phone))


def validate_user_code(user_code):
    """Validate user code format (alphanumeric with hyphens)."""
    pattern = r'^[a-zA-Z0-9\-_]{2,50}$'
    return bool(re.match(pattern, user_code))


def check_duplicate_user_code(user_code, exclude_id=None):
    """Check if user code already exists in the database."""
    query = User.query.filter_by(user_code=user_code)
    if exclude_id:
        query = query.filter(User.id != exclude_id)
    return query.first() is not None


def check_duplicate_email(email, exclude_id=None):
    """Check if email already exists in the database."""
    query = User.query.filter_by(email=email)
    if exclude_id:
        query = query.filter(User.id != exclude_id)
    return query.first() is not None


def validate_registration_data(data, exclude_id=None):
    """
    Validate all registration form data.
    Returns (is_valid, error_message).
    """
    # Required fields
    required = ['full_name', 'user_code', 'department', 'email']
    for field in required:
        if not data.get(field, '').strip():
            return False, f'{field.replace("_", " ").title()} is required.'
    
    # Email validation
    if not validate_email(data['email']):
        return False, 'Invalid email format.'
    
    # Phone validation
    if data.get('phone') and not validate_phone(data['phone']):
        return False, 'Invalid phone number format.'
    
    # User code validation
    if not validate_user_code(data['user_code']):
        return False, 'User code must be 2-50 alphanumeric characters.'
    
    # Duplicate checks
    if check_duplicate_user_code(data['user_code'], exclude_id):
        return False, 'This User Code / Roll Number already exists.'
    
    if check_duplicate_email(data['email'], exclude_id):
        return False, 'This email address is already registered.'
    
    return True, ''
