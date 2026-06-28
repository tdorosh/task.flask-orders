import enum

from sqlalchemy import CheckConstraint

from extensions import db
from utils.domain import DomainMixin


class OrderStatus(enum.Enum):
    NEW = "new"
    PAID = "paid"
    SHIPPED = "shipped"
    DONE = "done"
    CANCELLED = "cancelled"


class Order(DomainMixin, db.Model):
    __tablename__ = "orders"
    domain_class = "apps.orders.domain.OrderDomain"

    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey("clients.id"), nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)
    updated_at = db.Column(
        db.DateTime,
        server_default=db.func.now(),
        onupdate=db.func.now(),
        nullable=False,
    )
    status = db.Column(
        db.Enum(OrderStatus),
        default=OrderStatus.NEW,
        server_default=OrderStatus.NEW.name,
        nullable=False,
    )

    client = db.relationship("Client", backref="orders")
    items = db.relationship(
        "OrderItem", back_populates="order", cascade="all, delete-orphan"
    )

    __table_args__ = (db.Index("ix_orders_client_id_id", "client_id", "id"),)

    def __repr__(self):
        return f"<Order {self.id}: client={self.client_id} status={self.status.value}>"


class OrderItem(DomainMixin, db.Model):
    __tablename__ = "order_items"
    domain_class = "apps.orders.domain.OrderItemDomain"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(
        db.Integer, db.ForeignKey("orders.id"), index=True, nullable=False
    )
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    price = db.Column(db.Numeric(10, 2), nullable=False)

    order = db.relationship("Order", back_populates="items")
    product = db.relationship("Product")

    __table_args__ = (
        CheckConstraint("quantity > 0", name="check_order_item_quantity_positive"),
        CheckConstraint("price > 0", name="check_order_item_price_positive"),
    )

    def __repr__(self):
        return f"<OrderItem {self.id}: order={self.order_id} product={self.product_id}>"
