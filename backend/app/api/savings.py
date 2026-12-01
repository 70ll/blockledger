from datetime import datetime
from decimal import Decimal

from fastapi import APIRouter, HTTPException
from sqlalchemy import func, select

from app.api.deps import CurrentUser, DbSession
from app.models import SavingsEntry, SavingsGoal
from app.schemas.ledger import SavingsEntryInput, SavingsGoalInput, SavingsSummaryOut
from app.services.ledger import ZERO, money, to_db_utc, utc_iso

router = APIRouter(prefix="/savings", tags=["savings"])

ENTRY_LIMIT = 8


def entry_out(item: SavingsEntry) -> dict[str, object]:
    return {
        "id": item.id,
        "kind": item.kind,
        "amount": money(item.amount),
        "occurred_at": utc_iso(item.occurred_at),
        "note": item.note,
    }


def totals(db: DbSession, user_id: int) -> tuple[Decimal, Decimal]:
    rows = db.execute(
        select(SavingsEntry.kind, func.coalesce(func.sum(SavingsEntry.amount), 0))
        .where(SavingsEntry.user_id == user_id)
        .group_by(SavingsEntry.kind)
    ).all()
    values = {kind: Decimal(amount) for kind, amount in rows}
    return values.get("deposit", ZERO), values.get("withdraw", ZERO)


def summary(db: DbSession, user_id: int) -> dict[str, object]:
    deposited, withdrawn = totals(db, user_id)
    goal = db.scalar(select(SavingsGoal).where(SavingsGoal.user_id == user_id))
    entries = db.scalars(
        select(SavingsEntry)
        .where(SavingsEntry.user_id == user_id)
        .order_by(SavingsEntry.occurred_at.desc(), SavingsEntry.id.desc())
        .limit(ENTRY_LIMIT)
    ).all()
    return {
        "currency": "CNY",
        "balance": money(deposited - withdrawn),
        "total_deposited": money(deposited),
        "total_withdrawn": money(withdrawn),
        "goal": None
        if goal is None
        else {"name": goal.name, "target_amount": money(goal.target_amount)},
        "entries": [entry_out(item) for item in entries],
    }


def create_entry(db: DbSession, user_id: int, kind: str, body: SavingsEntryInput) -> dict[str, object]:
    amount = Decimal(body.amount)
    if kind == "withdraw":
        deposited, withdrawn = totals(db, user_id)
        if amount > deposited - withdrawn:
            raise HTTPException(status_code=422, detail="取出的金额不能超过当前储蓄余额")
    item = SavingsEntry(
        user_id=user_id,
        kind=kind,
        amount=amount,
        occurred_at=to_db_utc(body.occurred_at),
        note=body.note,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return entry_out(item)


@router.get("", response_model=SavingsSummaryOut)
def get_savings(user: CurrentUser, db: DbSession) -> dict[str, object]:
    return summary(db, user.id)


@router.post("/deposits", status_code=201, response_model=SavingsSummaryOut)
def deposit(body: SavingsEntryInput, user: CurrentUser, db: DbSession) -> dict[str, object]:
    create_entry(db, user.id, "deposit", body)
    return summary(db, user.id)


@router.post("/withdrawals", status_code=201, response_model=SavingsSummaryOut)
def withdraw(body: SavingsEntryInput, user: CurrentUser, db: DbSession) -> dict[str, object]:
    create_entry(db, user.id, "withdraw", body)
    return summary(db, user.id)


@router.put("/goal", response_model=SavingsSummaryOut)
def put_goal(body: SavingsGoalInput, user: CurrentUser, db: DbSession) -> dict[str, object]:
    goal = db.scalar(select(SavingsGoal).where(SavingsGoal.user_id == user.id))
    if goal is None:
        goal = SavingsGoal(user_id=user.id)
        db.add(goal)
    goal.name = body.name
    goal.target_amount = Decimal(body.target_amount)
    db.commit()
    return summary(db, user.id)
