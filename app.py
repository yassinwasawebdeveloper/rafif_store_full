import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'

def create_app():
    app = Flask(__name__, static_folder='static', template_folder='templates')
    app.config.from_object('config.Config')

    # ensure instance and upload folder exist
    os.makedirs(os.path.join(app.instance_path), exist_ok=True)
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    # import blueprints
    from auth.routes import auth_bp
    from main.routes import main_bp
    from admin.routes import admin_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')

    # simple shell context
    @app.shell_context_processor
    def make_shell_context():
        from models import User, Product, Order
        return {'db': db, 'User': User, 'Product': Product, 'Order': Order}

    return app

# allow running with `python app.py`
if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
