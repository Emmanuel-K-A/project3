from flask import Flask
from .routes import bp


def create_app():
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB upload limit
    PrometheusMetrics(app, group_by="endpoint")
    app.register_blueprint(bp)
    return app
