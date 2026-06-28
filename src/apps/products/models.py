from sqlalchemy import CheckConstraint

from extensions import db
from utils.domain import DomainMixin


class Product(DomainMixin, db.Model):
    __tablename__ = "products"
    domain_class = "apps.products.domain.ProductDomain"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    stock = db.Column(db.Integer, nullable=False, default=0)
    reserved_stock = db.Column(db.Integer, nullable=False, default=0)

    __table_args__ = (
        CheckConstraint("price > 0", name="check_product_price_positive"),
        CheckConstraint("stock >= 0", name="check_product_stock_non_negative"),
        CheckConstraint(
            "reserved_stock >= 0", name="check_product_reserved_non_negative"
        ),
        CheckConstraint(
            "stock >= reserved_stock",
            name="check_product_stock_gte_reserved",
        ),
        CheckConstraint("trim(title) != ''", name="check_product_title_not_empty"),
    )

    def __repr__(self):
        return f"<Product {self.id}: {self.title}>"
