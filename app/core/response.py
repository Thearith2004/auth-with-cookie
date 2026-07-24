"""
Standard API Response Envelope & Pagination Helper (Python/FastAPI equivalent to Laravel BaseController)
"""
from math import ceil
from typing import Generic, TypeVar, Optional, List, Any
from pydantic import BaseModel, Field

T = TypeVar("T")


# ── Pagination Metadata Schema ────────────────────────────────────────────────

class PaginationMeta(BaseModel):
    page: int
    per_page: int
    total: int
    total_pages: int
    has_prev: bool
    has_next: bool


# ── Generic API Response Schema ───────────────────────────────────────────────

class ApiResponse(BaseModel, Generic[T]):
    success: bool = True
    message: str
    data: Optional[T] = None
    meta: Optional[PaginationMeta] = None


# ── Helper Functions for Response Payloads ─────────────────────────────────────

def success_response(message: str, data: Any = None, meta: Optional[PaginationMeta] = None) -> dict:
    """Standard success response payload"""
    payload = {
        "success": True,
        "message": message,
    }
    if data is not None:
        payload["data"] = data
    if meta is not None:
        payload["meta"] = meta.model_dump() if isinstance(meta, BaseModel) else meta
    return payload


def error_response(message: str, data: Any = None) -> dict:
    """Standard error response payload"""
    payload = {
        "success": False,
        "message": message,
    }
    if data is not None:
        payload["data"] = data
    return payload


# ── Page Parameters Dependency & Paginator ─────────────────────────────────────

class PageParams(BaseModel):
    page: int = Field(default=1, ge=1, description="Page number (1-indexed)")
    per_page: int = Field(default=10, ge=1, le=100, description="Items per page (1-100)")

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.per_page


def paginate(query, page_params: PageParams):
    """
    Paginate a SQLAlchemy query and return (items, meta).
    Usage:
        items, meta = paginate(db.query(Product), page_params)
        return success_response("Products retrieved successfully", items, meta)
    """
    total = query.count()
    items = query.offset(page_params.offset).limit(page_params.per_page).all()
    total_pages = ceil(total / page_params.per_page) if total > 0 else 1

    meta = PaginationMeta(
        page=page_params.page,
        per_page=page_params.per_page,
        total=total,
        total_pages=total_pages,
        has_prev=page_params.page > 1,
        has_next=page_params.page < total_pages,
    )
    return items, meta
