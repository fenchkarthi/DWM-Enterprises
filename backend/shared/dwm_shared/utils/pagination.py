import math
from typing import TypeVar, Sequence
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import Select
from dwm_shared.schemas.common import PaginatedData

T = TypeVar("T")

async def paginate_query(
    db: AsyncSession,
    query: Select,
    page: int,
    page_size: int
) -> tuple[Sequence[T], int, int]:
    """Paginates a SQLAlchemy query."""
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)
    
    # Calculate offset
    offset = (page - 1) * page_size
    paginated_query = query.offset(offset).limit(page_size)
    
    result = await db.execute(paginated_query)
    items = result.scalars().all()
    
    total_pages = math.ceil(total / page_size) if total > 0 else 1
    
    return items, total, total_pages
