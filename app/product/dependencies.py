from typing import Annotated

from fastapi import Depends, Query

from app.product.schemas import SortField


def pagination_params(
    page: Annotated[int, Query(ge=1, description="Page number")] = 1,
    size: Annotated[int, Query(ge=1, le=100, description="Items per page")] = 20,
    sort: Annotated[SortField, Query(description="Sort field")] = "-created_on",
) -> dict:
    return {"page": page, "size": size, "sort": sort}
