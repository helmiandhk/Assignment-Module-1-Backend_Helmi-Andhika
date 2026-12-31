from sqlalchemy import text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from werkzeug.security import generate_password_hash

from utils import db

ORDER_STATUSES = ("pending", "paid", "shipped", "delivered", "cancelled")
ACTIVE_ORDER_STATUSES = ("pending", "paid", "shipped")

order_items = db.Table(
    "order_items",
    db.Column(
        "order_item_id",
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    ),
    db.Column(
        "order_id",
        UUID(as_uuid=True),
        db.ForeignKey("orders.order_id", ondelete="CASCADE"),
        nullable=False,
    ),
    db.Column(
        "product_id",
        UUID(as_uuid=True),
        db.ForeignKey("products.product_id", ondelete="RESTRICT"),
        nullable=False,
    ),
    db.Column("quantity", db.Integer, nullable=False),
    db.Column("unit_price", db.Numeric(12, 2), nullable=False),
    db.UniqueConstraint("order_id", "product_id", name="order_items_order_product_unique"),
)

class User(db.Model):
    __tablename__ = "users"

    user_id = db.Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    username = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(
        db.DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    role = db.Column(db.String(50), nullable=False, server_default="user")

    orders = db.relationship("Order", back_populates="user")

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)

    def to_dict(self):

        return {
            "user_id": str(self.user_id),
            "username": self.username,
            "email": self.email,
            "role": self.role,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

class Category(db.Model):
    __tablename__ = "categories"

    category_id = db.Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text)

    products = db.relationship(
        "Product", back_populates="category", passive_deletes="all"
    )

    def to_dict(self, include_products=False):
        data = {
            "category_id": str(self.category_id),
            "name": self.name,
            "description": self.description,
        }
        if include_products:
            data["products"] = [
                {
                    "product_id": str(p.product_id),
                    "name": p.name,
                    "price": float(p.price),
                }
                for p in self.products
            ]
        return data

class Product(db.Model):
    __tablename__ = "products"

    product_id = db.Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    category_id = db.Column(
        UUID(as_uuid=True),
        db.ForeignKey("categories.category_id", ondelete="RESTRICT"),
        nullable=False,
    )
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Numeric(12, 2), nullable=False)
    stock = db.Column(db.Integer, nullable=False, server_default="0")
    created_at = db.Column(
        db.DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    category = db.relationship("Category", back_populates="products")
    orders = db.relationship(
        "Order",
        secondary=order_items,
        back_populates="products",
        passive_deletes="all",
    )

    def to_dict(self):
        return {
            "product_id": str(self.product_id),
            "name": self.name,
            "description": self.description,
            "price": float(self.price),
            "stock": self.stock,
            "category_id": str(self.category_id),
            "category": self.category.name if self.category else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

class Order(db.Model):
    __tablename__ = "orders"

    order_id = db.Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    user_id = db.Column(
        UUID(as_uuid=True),
        db.ForeignKey("users.user_id", ondelete="RESTRICT"),
        nullable=False,
    )
    total_amount = db.Column(db.Numeric(12, 2), nullable=False)
    status = db.Column(db.String(20), nullable=False, server_default="pending")
    ordered_at = db.Column(
        db.DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    user = db.relationship("User", back_populates="orders")
    products = db.relationship("Product", secondary=order_items, back_populates="orders")