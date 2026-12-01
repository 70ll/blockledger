from typing import Literal

from fastapi import APIRouter
from sqlalchemy import select

from app.api.deps import CurrentUser, DbSession
from app.models import Category
from app.schemas.ledger import CategoryOut

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("", response_model=list[CategoryOut])
def list_categories(
    user: CurrentUser,
    db: DbSession,
    kind: Literal["income", "expense"] | None = None,
) -> list[Category]:
    query = select(Category).where(Category.user_id == user.id)
    if kind is not None:
        query = query.where(Category.kind == kind)
    return list(db.scalars(query.order_by(Category.kind, Category.id)).all())
