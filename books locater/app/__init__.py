import os
from flask import Flask
from .config import Config
from .extensions import db, login_manager


def create_app() -> Flask:
    app = Flask(__name__, instance_relative_config=True, static_folder="static", template_folder="templates")

    # Ensure instance folder exists
    try:
        os.makedirs(app.instance_path, exist_ok=True)
    except OSError:
        pass

    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)

    # Import models so they are registered with SQLAlchemy metadata
    from . import models  # noqa: F401

    # Register blueprints
    from .blueprints.main import bp as main_bp
    from .blueprints.search import bp as search_bp
    from .blueprints.admin import bp as admin_bp
    from .blueprints.api import bp as api_bp
    from .blueprints.auth import bp as auth_bp
    from .blueprints.shelves import bp as shelves_bp
    from .blueprints.users import bp as users_api_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(search_bp, url_prefix="/search")
    app.register_blueprint(api_bp, url_prefix="/api")
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(shelves_bp, url_prefix="/shelves")
    app.register_blueprint(users_api_bp)

    @app.cli.command("init-db")
    def init_db_command():
        """Create all database tables."""
        with app.app_context():
            db.create_all()
            print("Database tables created.")

    @app.cli.command("seed")
    def seed_command():
        from .seed import seed_data
        with app.app_context():
            db.create_all()
            seed_data()
            print("Seeded sample data, admin admin@example.com / admin123")

    return app
