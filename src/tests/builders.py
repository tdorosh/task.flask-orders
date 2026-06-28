import uuid
from decimal import Decimal

from apps.auth.models import User
from apps.clients.models import Client
from apps.orders.models import Order, OrderItem, OrderStatus
from apps.products.models import Product
from extensions import db
from utils.security import hash_password


def make_user(email=None, password="password", **kwargs) -> User:
    user = User(
        email=email or f"{uuid.uuid4()}@test.com",
        password_hash=hash_password(password),
        **kwargs,
    )
    db.session.add(user)
    db.session.flush()
    return user


def make_client(user_id, name="Test Client", phone="+38099123456") -> Client:
    client = Client(user_id=user_id, name=name, phone=phone)
    db.session.add(client)
    db.session.flush()
    return client


def make_product(title="Phone", price=Decimal("100.00"), stock=10, reserved_stock=0):
    product = Product(
        title=title,
        price=price,
        stock=stock,
        reserved_stock=reserved_stock,
    )
    db.session.add(product)
    db.session.flush()
    return product


def make_order(client_id, status=OrderStatus.NEW):
    order = Order(client_id=client_id, status=status)
    db.session.add(order)
    db.session.flush()
    return order


def make_order_item(order, product, quantity=1, price=None):
    item = OrderItem(
        order_id=order.id,
        product_id=product.id,
        quantity=quantity,
        price=price or product.price,
    )
    db.session.add(item)
    db.session.flush()
    return item
