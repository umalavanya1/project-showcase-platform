from flask import Flask
from flask_cors import CORS
from flask_login import LoginManager
from flask_mail import Mail
from itsdangerous import URLSafeTimedSerializer
import pytz
from dotenv import load_dotenv
import os
from models import db, bcrypt   

mail = Mail()
login_manager = LoginManager()
IST = pytz.timezone('Asia/Kolkata')

def create_app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///project_showcase.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)

    load_dotenv()

    app.config['MAIL_SERVER'] = os.getenv('MAIL_SERVER')
    app.config['MAIL_PORT'] = int(os.getenv('MAIL_PORT', 587))
    app.config['MAIL_USE_TLS'] = os.getenv('MAIL_USE_TLS') == 'True'
    app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
    app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
    app.config['MAIL_DEFAULT_SENDER'] = os.getenv('MAIL_DEFAULT_SENDER')
    app.config['MAIL_USE_SSL'] = os.getenv('MAIL_USE_SSL') == 'True'
    app.config['MAIL_DEBUG'] = os.getenv('MAIL_DEBUG') == 'True'
    app.config['WTF_CSRF_ENABLED'] = os.getenv('WTF_CSRF_ENABLED') == 'True'
    app.config['SECURITY_PASSWORD_SALT'] = os.getenv('SECURITY_PASSWORD_SALT')

    # Ensure all required configurations are set
    required_configs = ['MAIL_SERVER', 'MAIL_USERNAME', 'MAIL_PASSWORD', 'SECRET_KEY']
    for config in required_configs:
        if not app.config[config]:
            raise ValueError(f"{config} is not configured in the .env file")

    bcrypt.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'authenticate.login'
    mail.init_app(app)
    app.config['MAIL_DEBUG'] = True
    app.serializer = URLSafeTimedSerializer(app.config['SECRET_KEY'])
    CORS(app)

    from models import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, user_id)
    
    # Teardown session after each request
    @app.teardown_appcontext
    def shutdown_session(exception=None):
        db.session.remove()

    # Error handling
    @app.errorhandler(404)
    def page_not_found(e):
        return {"error": "Page not found"}, 404

    @app.errorhandler(500)
    def internal_error(e):
        return {"error": "Internal server error"}, 500
    
    from authenticate import app as auth_app
    from student import app as student_app
    from faculty import app as faculty_app
    from projects import app as project_app

    # Register blueprints or attach routes from other files

    app.register_blueprint(auth_app)
    app.register_blueprint(student_app)
    app.register_blueprint(faculty_app)
    app.register_blueprint(project_app)

    return app

if __name__ == '__main__':
    app = create_app()

    # Create database tables if they don't exist
    with app.app_context():
        db.create_all()

    app.run(debug=True)
