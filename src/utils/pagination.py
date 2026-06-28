from flask import current_app, request
from flask_sqlalchemy.model import Model
from flask_sqlalchemy.query import Query
from marshmallow import Schema


def get_cursor_params() -> tuple[int | None, int]:
    default = current_app.config["DEFAULT_PAGE_SIZE"]
    max_size = current_app.config["MAX_PAGE_SIZE"]

    cursor = request.args.get("cursor", type=int)
    limit = min(request.args.get("limit", type=int, default=default), max_size)

    return cursor, limit


def paginate_cursor_by_id(
    *, query: Query, model: type[Model], schema: Schema, desc: bool = True
):
    cursor_id, limit = get_cursor_params()

    field = model.id

    if cursor_id is not None:
        query = query.filter(field < cursor_id if desc else field > cursor_id)

    query = query.order_by(field.desc() if desc else field.asc())

    rows = query.limit(limit + 1).all()
    items = rows[:limit]
    next_cursor = items[-1].id if len(rows) > limit else None

    return {
        "items": schema.dump(items),
        "next_cursor": next_cursor,
    }, 200
