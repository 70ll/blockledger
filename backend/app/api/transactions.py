from decimal import Decimal

from fastapi import APIRouter, HTTPException
from sqlalchemy import select

from app.api.deps import CurrentUser, DbSession
from app.models import Category, Transaction
from app.schemas.ledger import TransactionCreate, TransactionOut, TransactionUpdate
from app.services.ledger import month_bounds, to_db_utc, transaction_out

router = APIRouter(prefix="/transactions", tags=["transactions"])


def require_category(db: DbSession, user_id: int, category_id: int, kind: str) -> None:
    category = db.scalar(
        select(Category).where(
            Category.id == category_id,
            Category.user_id == user_id,
            Category.kind == kind,
        )
    )
    if category is None:
        raise HTTPException(status_code=422, detail="Category must belong to the user and match kind")


def require_transaction(db: DbSession, user_id: int, transaction_id: int) -> Transaction:
    item = db.scalar(select(Transaction).where(Transaction.id == transaction_id, Transaction.user_id == user_id))
    if item is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return item


@router.get("", response_model=list[TransactionOut])
def list_transactions(month: str, user: CurrentUser, db: DbSession) -> list[dict[str, object]]:
    start, end = month_bounds(month, user.timezone)
    items = db.scalars(
        select(Transaction)
        .where(
            Transaction.user_id == user.id,
            Transaction.occurred_at >= start,
            Transaction.occurred_at < end,
        )
        .order_by(Transaction.occurred_at.desc(), Transaction.id.desc())
    ).all()
    return [transaction_out(item) for item in items]


@router.post("", status_code=201, response_model=TransactionOut)
def create_transaction(body: TransactionCreate, user: CurrentUser, db: DbSession) -> dict[str, object]:
    require_category(db, user.id, body.category_id, body.kind)
    item = Transaction(
        user_id=user.id,
        category_id=body.category_id,
        kind=body.kind,
        amount=Decimal(body.amount),
        occurred_at=to_db_utc(body.occurred_at),
        note=body.note,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return transaction_out(item)


@router.get("/{transaction_id}", response_model=TransactionOut)
def get_transaction(transaction_id: int, user: CurrentUser, db: DbSession) -> dict[str, object]:
    return transaction_out(require_transaction(db, user.id, transaction_id))


@router.patch("/{transaction_id}", response_model=TransactionOut)
def update_transaction(
    transaction_id: int, body: TransactionUpdate, user: CurrentUser, db: DbSession
) -> dict[str, object]:
    item = require_transaction(db, user.id, transaction_id)
    fields = body.model_fields_set
    for field in ("kind", "category_id", "occurred_at"):
        if field in fields and getattr(body, field) is None:
            raise HTTPException(status_code=422, detail=f"{field} cannot be null")
    kind = body.kind if "kind" in fields else item.kind
    category_id = body.category_id if "category_id" in fields else item.category_id
    if "kind" in fields or "category_id" in fields:
        require_category(db, user.id, category_id, kind)
    if "kind" in fields:
        item.kind = kind
    if "category_id" in fields:
        item.category_id = category_id
    if "amount" in fields:
        item.amount = Decimal(body.amount)
    if "occurred_at" in fields:
        item.occurred_at = to_db_utc(body.occurred_at)
    if "note" in fields:
        item.note = body.note
    db.commit()
    db.refresh(item)
    return transaction_out(item)


@router.delete("/{transaction_id}", status_code=204)
def delete_transaction(transaction_id: int, user: CurrentUser, db: DbSession) -> None:
    item = require_transaction(db, user.id, transaction_id)
    db.delete(item)
    db.commit()
