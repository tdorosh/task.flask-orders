from extensions import db

from .dto import CreateProductDTO
from .models import Product


def create_product_service(dto: CreateProductDTO) -> Product:
    product = Product(
        title=dto.title,
        price=dto.price,
        stock=dto.stock,
    )

    db.session.add(product)
    db.session.flush()

    return product
