from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from models import User
from utils import db

products_bp = Blueprint("products", __name__)

PRODUCTS = [
    {"id": 1, "name": "Wireless Bluetooth Earbuds", "price": 349000, "stock": 120, "category": "Electronics"},
    {"id": 2, "name": "Mechanical Keyboard 75%", "price": 799000, "stock": 45, "category": "Electronics"},
    {"id": 3, "name": "Men's Cotton Polo Shirt", "price": 159000, "stock": 150, "category": "Fashion"},
    {"id": 4, "name": "Stainless Steel Water Bottle 750ml", "price": 129000, "stock": 300, "category": "Home & Kitchen"},
    {"id": 5, "name": "Clean Code (Paperback)", "price": 389000, "stock": 40, "category": "Books"},
]


@products_bp.route("/products", methods=["GET"])
def list_products():
    return jsonify(PRODUCTS), 200

@products_bp.route("/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    product = next((p for p in PRODUCTS if p["id"] == product_id), None)
    if product is None:
        return jsonify({"error": "Product not found"}), 404
    return jsonify(product), 200


users_bp = Blueprint("users", __name__)


@users_bp.route("/users/register", methods=["POST"])
def register_user():
    data = request.get_json(silent=True) or {}

    required = ["username", "email", "password"]
    missing = [
        f for f in required
        if not isinstance(data.get(f), str) or not data[f].strip()
    ]
    if missing:
        return jsonify({"error": "missing or invalid fields", "fields": missing}), 400

    user = User(
        username=data["username"].strip(),
        email=data["email"].strip().lower(),
    )
    user.set_password(data["password"])
    db.session.add(user)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "email already exists"}), 409
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "database error"}), 500

    return jsonify({"message": "user is registered", "user": user.to_dict()}), 201


@users_bp.route("/users/<uuid:user_id>", methods=["GET"])
def get_user(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        return jsonify({"error": "user not found"}), 404
    return jsonify(user.to_dict()), 200