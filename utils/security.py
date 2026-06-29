"""
Security Utilities
Face Attendance System
"""
import os
import re
import secrets
from functools import wraps
from flask import redirect, url_for, flash
from flask_login import current_user


def generate_token(length=32):
    """Generate a secure random token."""
    return secrets.token_hex(length)


def sanitize_filename(filename):
    """Sanitize a filename to prevent path traversal."""
    # Remove any directory components
    filename = os.path.basename(filename)
    # Remove any non-alphanumeric characters except dots, hyphens, underscores
    filename = re.sub(r'[^\w\s\-.]', '', filename)
    # Replace spaces with underscores
    filename = filename.replace(' ', '_')
    return filename


def admin_required(f):
    """Decorator to require admin authentication."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function
