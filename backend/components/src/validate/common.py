from pydantic import BaseModel, ConfigDict


class PaginatedResponse(BaseModel):
    """Generic wrapper for paginated list responses."""

    model_config = ConfigDict(from_attributes=True)

    items: list
    total: int
    page: int
    page_size: int
