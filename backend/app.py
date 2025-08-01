from flask import Flask
from config import Config
from extensions import db, migrate, jwt, limiter, cors
from error_handlers import register_error_handlers
from routes.videos import videos_bp

import logging


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Logging
    handler = logging.StreamHandler()
    handler.setLevel(logging.INFO)
    app.logger.addHandler(handler)
    app.logger.setLevel(logging.INFO)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    limiter.init_app(app)
    cors.init_app(app, resources={r"/videos/*": {"origins": app.config['CORS_ORIGINS']}})

    # Register error handlers
    register_error_handlers(app)

    # Register blueprints
    app.register_blueprint(videos_bp, url_prefix='/videos')

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000)
