"""
Database Initialization Script
Face Attendance System

Run this script to create all database tables and seed the default admin account.
Usage: python database/init_db.py
"""
import sys
import os

# Add project root to Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from flask import Flask
from config import Config
from models import db
from models.admin import Admin
from models.user import User
from models.attendance import Attendance, UnknownFace


def init_database():
    """Initialize the database and create default admin."""
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Ensure database directory exists
    db_dir = os.path.join(os.path.dirname(__file__))
    os.makedirs(db_dir, exist_ok=True)
    
    # Ensure upload directories exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['UNKNOWN_FACES_FOLDER'], exist_ok=True)
    
    db.init_app(app)
    
    with app.app_context():
        # Create all tables
        db.create_all()
        print("✅ Database tables created successfully!")
        
        # Check if default admin exists
        admin = Admin.query.filter_by(username=Config.DEFAULT_ADMIN_USER).first()
        if not admin:
            admin = Admin(
                username=Config.DEFAULT_ADMIN_USER,
                email=Config.DEFAULT_ADMIN_EMAIL,
            )
            admin.set_password(Config.DEFAULT_ADMIN_PASS)
            db.session.add(admin)
            db.session.commit()
            print(f"✅ Default admin created:")
            print(f"   Username: {Config.DEFAULT_ADMIN_USER}")
            print(f"   Password: {Config.DEFAULT_ADMIN_PASS}")
        else:
            print("ℹ️  Default admin already exists.")
        
        print("\n🎉 Database initialization complete!")
        print(f"📁 Database location: {app.config['SQLALCHEMY_DATABASE_URI']}")


if __name__ == '__main__':
    init_database()
