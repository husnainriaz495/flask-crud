import os
import logging
from logging.handlers import RotatingFileHandler

from flask import Flask, jsonify, render_template
from apscheduler.schedulers.background import BackgroundScheduler

from config import Config
from auth import auth_bp
from routes import items_bp
from archive import archive_old_items
from dotenv import load_dotenv
load_dotenv()

def setup_logging(app):
    os.makedirs(Config.LOG_DIR, exist_ok=True)

    handler = RotatingFileHandler(Config.LOG_FILE, maxBytes=1_000_000, backupCount=3)
    handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))

    app.logger.addHandler(handler)
    app.logger.setLevel(logging.INFO)


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    os.makedirs(Config.ARCHIVE_DIR, exist_ok=True)

    setup_logging(app)

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(items_bp, url_prefix="/api")


    @app.route("/")
    def home():
        return render_template("index.html")

    @app.route("/ping")
    def ping():
        return jsonify({"status": "ok", "message": "Backend is running!"})

    scheduler = BackgroundScheduler()
    scheduler.add_job(func=lambda: archive_old_items(app), trigger="interval", hours=24)
    scheduler.start()


    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error": "endpoint does not exist"}), 404


    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({"error": "method not allowed on this endpoint"}), 405

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=False, port=5000)