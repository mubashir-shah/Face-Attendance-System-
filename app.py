"""
Face Attendance System - Main Application
Flask application entry point.
"""
import os
import logging
from flask import Flask
from config import config, Config
from models import db, login_manager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_app(config_name='default'):
    """Application factory."""
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Ensure directories exist
    os.makedirs(os.path.join(app.root_path, 'database'), exist_ok=True)
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['UNKNOWN_FACES_FOLDER'], exist_ok=True)
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    
    # Register blueprints
    from routes.auth_routes import auth_bp
    from routes.dashboard_routes import dashboard_bp
    from routes.user_routes import user_bp
    from routes.attendance_routes import attendance_bp
    from routes.report_routes import report_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(user_bp, url_prefix='/users')
    app.register_blueprint(attendance_bp, url_prefix='/attendance')
    app.register_blueprint(report_bp)
    
    # Create tables and seed admin on first run
    with app.app_context():
        db.create_all()
        
        from models.admin import Admin
        admin = Admin.query.filter_by(username=Config.DEFAULT_ADMIN_USER).first()
        if not admin:
            admin = Admin(
                username=Config.DEFAULT_ADMIN_USER,
                email=Config.DEFAULT_ADMIN_EMAIL,
            )
            admin.set_password(Config.DEFAULT_ADMIN_PASS)
            db.session.add(admin)
            db.session.commit()
            logger.info(f"Default admin created: {Config.DEFAULT_ADMIN_USER}")
        
        # Load known faces into memory
        from models.user import User
        from services.face_service import face_service
        users = User.query.filter_by(status='active').all()
        face_service.load_known_faces(users)
    
    logger.info(f"🚀 {Config.APP_NAME} v{Config.APP_VERSION} started!")
    return app


# Create application instance
app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)
