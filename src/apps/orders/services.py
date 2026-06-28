from decimal import Decimal

from apps.orders.models import Order, OrderItem
from apps.products.models import Product
from extensions import db
from repositories import order_repo, product_repo
from utils.exceptions import DomainError, NotFoundError
from utils.pricing import calculate_total

from .dto import OrderItemDTO


class OrderService:
    """
    Order business operations.

    Methods that change order/product state must be called inside an active
    transaction managed by the entrypoint, such as a route, CLI command, or worker.
    This service may flush pending changes, but it does not commit or rollback.
    """

    def calculate(self, items: list[OrderItemDTO]) -> Decimal:
        self._validate_items(items)

        product_ids = self._extract_product_ids(items)
        rows = product_repo.get_product_prices(product_ids)
        price_map = {row.id: row.price for row in rows}
        self._ensure_exists(price_map, product_ids, label="Products")

        return calculate_total(
            prices=[price_map[item.product_id] for item in items],
            quantities=[item.quantity for item in items],
        )

    def place(self, *, client_id: int, items: list[OrderItemDTO]) -> Order:
        """
        Create an order and reserve product stock.

        Must be called inside an active transaction. Product rows are locked
        until the surrounding transaction commits or rolls back.
        """
        self._validate_items(items)

        product_ids = self._extract_product_ids(items)
        products = product_repo.get_products_for_update(product_ids)
        product_map = self._to_map(products)
        self._ensure_exists(product_map, product_ids, label="Products")

        order = Order(client_id=client_id)
        db.session.add(order)

        for item in items:
            self._add_item(
                order=order,
                product=product_map[item.product_id],
                quantity=item.quantity,
            )

        db.session.flush()
        return order

    def cancel(self, *, order_id: int, client_id: int) -> Order:
        """
        Cancel an order and release reserved product stock.

        Must be called inside an active transaction. The order row and product
        rows are locked until the surrounding transaction commits or rolls back.
        """
        order = order_repo.get_order_for_update(
            order_id=order_id,
            client_id=client_id,
        )

        if not order:
            raise NotFoundError(f"Order {order_id} not found")

        product_ids = [item.product_id for item in order.items]
        products = product_repo.get_products_for_update(product_ids)
        product_map = self._to_map(products)

        order.domain.cancel()

        for item in order.items:
            product_map[item.product_id].domain.release(item.quantity)

        db.session.flush()
        return order

    def _validate_items(self, items: list[OrderItemDTO]) -> None:
        if not items:
            raise DomainError("Order must have at least one item")

        if any(item.quantity < 1 for item in items):
            raise DomainError("Item quantity must be at least 1")

    def _add_item(self, *, order: Order, product: Product, quantity: int) -> OrderItem:
        product.domain.reserve(quantity)

        item = OrderItem(
            product=product,
            quantity=quantity,
            price=product.price,
        )

        order.items.append(item)
        return item

    def _extract_product_ids(self, items: list[OrderItemDTO]) -> list[int]:
        return [item.product_id for item in items]

    def _to_map(self, products: list[Product]) -> dict[int, Product]:
        return {product.id: product for product in products}

    def _ensure_exists(
        self, obj_map: dict, ids: list[int], label: str = "Objects"
    ) -> None:
        missing = set(ids) - set(obj_map.keys())

        if missing:
            raise NotFoundError(f"{label} not found: {missing}")


order_service = OrderService()
