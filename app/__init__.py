from flask import Flask, jsonify
from .config import CONFIG_MAP
from .extensions import db, migrate


def create_app(config_name="development"):
    app = Flask(__name__)

    if config_name not in CONFIG_MAP:
        raise ValueError(f"Unknown config_name: {config_name}")

    app.config.from_object(CONFIG_MAP[config_name])

    db.init_app(app)
    migrate.init_app(app, db)

    from . import models
    from .routes import main_bp
    from .auth import auth_bp
    from .admin import admin_bp
    from .tasks import tasks_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(tasks_bp)

    @app.errorhandler(400)
    def handle_bad_request(error):
        return jsonify({"code": "BAD_REQUEST", "message": "Bad request."}), 400

    @app.errorhandler(401)
    def handle_unauthorized(error):
        return jsonify({"code": "UNAUTHORIZED", "message": "Authentication required."}), 401

    @app.errorhandler(403)
    def handle_forbidden(error):
        return jsonify({"code": "FORBIDDEN", "message": "Access forbidden."}), 403

    @app.errorhandler(404)
    def handle_not_found(error):
        return jsonify({"code": "NOT_FOUND", "message": "Resource not found."}), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(error):
        return jsonify({"code": "METHOD_NOT_ALLOWED", "message": "Method not allowed."}), 405

    @app.errorhandler(500)
    def handle_internal_server_error(error):
        return jsonify({"code": "INTERNAL_SERVER_ERROR", "message": "An unexpected error occurred."}), 500

    return app
