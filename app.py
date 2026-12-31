from flask import Flask, jsonify
from sqlalchemy import text
from flask_migrate import Migrate
from config import Config
from routes import categories_bp, products_bp, users_bp
from utils import db
import models


app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
migrate = Migrate(app, db)

app.register_blueprint(categories_bp)
app.register_blueprint(products_bp)
app.register_blueprint(users_bp)


@app.route("/")
def home():
    return "RevoShop API is running"

@app.route("/health/db")
def health_db():
    try:
        db.session.execute(text("SELECT 1"))
        return jsonify({"database": "connected"}), 200
    except Exception:
        app.logger.exception("Database connection failed")
        return jsonify({"database": "connection failed"}), 500


if __name__ == "__main__":
    app.run(debug=Config.DEBUG)