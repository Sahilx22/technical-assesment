from app.core.exceptions import NotFoundError


class ItemNotFoundError(NotFoundError):
    error_code = "ITEM_NOT_FOUND"
    message = "Item not found"
