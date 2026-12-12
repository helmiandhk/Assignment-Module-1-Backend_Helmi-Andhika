from flask import Blueprint, jsonify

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