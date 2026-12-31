import uuid
from decimal import Decimal

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import joinedload

from models import ACTIVE_ORDER_STATUSES, Category, Order, Product, User, order_items
from utils import db
from validation import validate_category_data, validate_product_data


#---Helper---
def get_json_object():
    """Ambil body JSON; kembalikan None kalau bukan JSON object."""
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else None

def commit_or_error(conflict_message):
    """Commit session. Kalau gagal: rollback dan kembalikan response error."""
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": conflict_message}), 409
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Database error"}), 500
    return None


#---Products---
products_bp = Blueprint("products", __name__)

@products_bp.route("/products", methods=["GET"])
def get_products():
    products = db.session.scalars(
        db.select(Product)
        .options(joinedload(Product.category))
        .order_by(Product.created_at, Product.name)
    ).all()
    return jsonify([p.to_dict() for p in products]), 200


@products_bp.route("/products/<uuid:product_id>", methods=["GET"])
def get_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": "Product not found"}), 404
    return jsonify(product.to_dict()), 200


@products_bp.route("/products", methods=["POST"])
def create_product():
    data = get_json_object()
    if data is None:
        return jsonify({"error": "Request body must be a JSON object"}), 400

    error, code = validate_product_data(data, require_all=True)
    if error:
        return jsonify({"error": error}), code

    category_id = uuid.UUID(data["category_id"])
    if db.session.get(Category, category_id) is None:
        return jsonify({"error": "Category not found"}), 404

    product = Product(
        name=data["name"].strip(),
        description=data.get("description"),
        price=Decimal(str(data["price"])),
        stock=data.get("stock", 0),
        category_id=category_id,
    )
    db.session.add(product)

    error_response = commit_or_error("Could not create product")
    if error_response:
        return error_response
    return jsonify(product.to_dict()), 201


@products_bp.route("/products/<uuid:product_id>", methods=["PUT"])
def update_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": "Product not found"}), 404

    data = get_json_object()
    if data is None:
        return jsonify({"error": "Request body must be a JSON object"}), 400

    updatable = ("name", "description", "price", "stock", "category_id")
    if not any(field in data for field in updatable):
        return jsonify({"error": f"Provide at least one of: {', '.join(updatable)}"}), 400

    error, code = validate_product_data(data, require_all=False)
    if error:
        return jsonify({"error": error}), code

    if "category_id" in data:
        new_category_id = uuid.UUID(data["category_id"])
        if db.session.get(Category, new_category_id) is None:
            return jsonify({"error": "Category not found"}), 404
        product.category_id = new_category_id

    if "name" in data:
        product.name = data["name"].strip()
    if "description" in data:
        product.description = data["description"]
    if "price" in data:
        product.price = Decimal(str(data["price"]))
    if "stock" in data:
        product.stock = data["stock"]

    error_response = commit_or_error("Could not update product")
    if error_response:
        return error_response
    return jsonify(product.to_dict()), 200


@products_bp.route("/products/<uuid:product_id>", methods=["DELETE"])
def delete_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": "Product not found"}), 404

    active_count = db.session.scalar(
        db.select(db.func.count())
        .select_from(order_items)
        .join(Order, Order.order_id == order_items.c.order_id)
        .where(
            order_items.c.product_id == product_id,
            Order.status.in_(ACTIVE_ORDER_STATUSES),
        )
    )
    if active_count:
        return (
            jsonify(
                {"error": f"Cannot delete: {active_count} active order(s) still include this product"}
            ),
            409,
        )

    db.session.delete(product)
    error_response = commit_or_error(
        "Cannot delete: product is still referenced by existing orders"
    )
    if error_response:
        return error_response
    return jsonify({"message": f"Product {product_id} deleted successfully"}), 200


#---Categories---
categories_bp = Blueprint("categories", __name__)


@categories_bp.route("/categories", methods=["GET"])
def get_categories():
    categories = db.session.scalars(db.select(Category).order_by(Category.name)).all()
    return jsonify([c.to_dict() for c in categories]), 200


@categories_bp.route("/categories/<uuid:category_id>", methods=["GET"])
def get_category(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": "Category not found"}), 404
    return jsonify(category.to_dict(include_products=True)), 200


@categories_bp.route("/categories", methods=["POST"])
def create_category():
    data = get_json_object()
    if data is None:
        return jsonify({"error": "Request body must be a JSON object"}), 400

    error, code = validate_category_data(data, require_all=True)
    if error:
        return jsonify({"error": error}), code

    category = Category(
        name=data["name"].strip(),
        description=data.get("description"),
    )
    db.session.add(category)

    error_response = commit_or_error("Category name already exists")
    if error_response:
        return error_response
    return jsonify(category.to_dict()), 201


@categories_bp.route("/categories/<uuid:category_id>", methods=["PUT"])
def update_category(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": "Category not found"}), 404

    data = get_json_object()
    if data is None:
        return jsonify({"error": "Request body must be a JSON object"}), 400

    if "name" not in data and "description" not in data:
        return jsonify({"error": "Provide at least one of: name, description"}), 400

    error, code = validate_category_data(data, require_all=False)
    if error:
        return jsonify({"error": error}), code

    if "name" in data:
        category.name = data["name"].strip()
    if "description" in data:
        category.description = data["description"]

    error_response = commit_or_error("Category name already exists")
    if error_response:
        return error_response
    return jsonify(category.to_dict()), 200


@categories_bp.route("/categories/<uuid:category_id>", methods=["DELETE"])
def delete_category(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": "Category not found"}), 404

    product_count = db.session.scalar(
        db.select(db.func.count())
        .select_from(Product)
        .where(Product.category_id == category_id)
    )
    if product_count:
        return (
            jsonify(
                {"error": f"Cannot delete: {product_count} product(s) still belong to this category"}
            ),
            409,
        )

    db.session.delete(category)
    error_response = commit_or_error("Cannot delete: category is still referenced")
    if error_response:
        return error_response
    return jsonify({"message": f"Category {category_id} deleted successfully"}), 200


#---Users---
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