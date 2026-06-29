"""
Application Configuration
Face Attendance System
"""
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Base configuration class."""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'face-attendance-secret-key-change-in-production')
    
    # Database
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(BASE_DIR, 'database', 'attendance.db')}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Upload paths
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'captured_faces')
    UNKNOWN_FACES_FOLDER = os.path.join(BASE_DIR, 'static', 'unknown_faces')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max upload
    
    # Face recognition settings
    FACE_RECOGNITION_TOLERANCE = 0.45  # Lower = stricter matching
    FACE_RECOGNITION_MODEL = 'hog'     # 'hog' for CPU, 'cnn' for GPU
    FACE_ENCODING_JITTERS = 1          # Number of re-samples for encoding
    
    # Attendance settings
    ATTENDANCE_COOLDOWN_SECONDS = 300   # 5 min cooldown between markings
    ATTENDANCE_CONFIDENCE_THRESHOLD = 0.55  # Minimum confidence to mark
    
    # Default admin credentials
    DEFAULT_ADMIN_USER = 'admin'
    DEFAULT_ADMIN_EMAIL = 'admin@faceattendance.com'
    DEFAULT_ADMIN_PASS = 'admin123'
    
    # App settings
    APP_NAME = 'Face Attendance System'
    APP_VERSION = '1.0.0'


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True


class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False
    SECRET_KEY = os.environ.get('SECRET_KEY', os.urandom(32).hex())


# Active config
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
