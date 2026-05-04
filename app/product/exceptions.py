from app.core.exceptions import NotFoundError, ConflictError


class ProductNotFoundError(NotFoundError):
    error_code = "PRODUCT_NOT_FOUND"
    message = "Product not found"


class ProductConflictError(ConflictError):
    error_code = "PRODUCT_CONFLICT"
    message = "Product already exists"
