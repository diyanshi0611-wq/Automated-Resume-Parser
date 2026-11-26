from __future__ import annotations

import logging
import os
import sys
from pathlib import Path
from flask import Flask, jsonify, request
from werkzeug.exceptions import RequestEntityTooLarge

if sys.platform == "win32":
    _exe_dir = Path(sys.executable).resolve().parent
    if (_exe_dir / "vcruntime140.dll").exists():
        os.add_dll_directory(str(_exe_dir))

from config import Config
from db.connection import init_db, init_pool
from routes.api import api_bp
from routes.web import web_bp

logger = logging.getLogger(__name__)


def _try_init_database(app: Flask) -> None:
    try:
        init_pool(app.config["DATABASE_URL"])
        init_db()
        app.config["DB_READY"] = True
        app.config["DB_ERROR"] = ""
    except Exception as exc:
        logger.warning("PostgreSQL initialization failed: %s", exc)
        app.config["DB_READY"] = False
        app.config["DB_ERROR"] = str(exc)


def create_app(config_object: type[Config] | None = None) -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)
    cfg = config_object or Config
    app.config.from_object(cfg)
    app.config["UPLOAD_FOLDER"].mkdir(parents=True, exist_ok=True)
    app.config["DB_READY"] = False
    app.config["DB_ERROR"] = ""

    _try_init_database(app)

    @app.before_request
    def _ensure_db_if_recovered():
        if not app.config.get("DB_READY", False) and request.endpoint not in {"static"}:
            _try_init_database(app)

    @app.errorhandler(RequestEntityTooLarge)
    def _handle_file_too_large(_err):
        max_mb = app.config["MAX_CONTENT_LENGTH"] // (1024 * 1024)
        msg = f"Uploaded file exceeds the {max_mb} MB size limit."
        if request.path.startswith("/api/"):
            return jsonify({"error": msg}), 413
        return msg, 413

    app.register_blueprint(web_bp)
    app.register_blueprint(api_bp)
    return app


if __name__ == "__main__":
    application = create_app()
    application.run(host="127.0.0.1", port=5000, debug=True)
