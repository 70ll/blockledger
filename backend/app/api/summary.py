from decimal import Decimal

from fastapi import APIRouter
from sqlalchemy import func, select

from app.api.budgets import find_budget
from app.api.deps import CurrentUser, DbSession
from app.models import Transaction
from app.schemas.ledger import SummaryOut
from app.services.ledger import ZERO, budget_out, money, month_bounds

router = APIRouter(prefix="/summary", tags=["summary"])


@router.get("", response_model=SummaryOut)
def get_summary(month: str, user: CurrentUser, db: DbSession) -> dict[str, str]:
    start, end = month_bounds(month, user.timezone)
    totals = {"income": ZERO, "expense": ZERO}
    rows = db.execute(
        select(Transaction.kind, func.sum(Transaction.amount))
        .where(
            Transaction.user_id == user.id,
            Transaction.occurred_at >= start,
            Transaction.occurred_at < end,
        )
        .group_by(Transaction.kind)
    )
    for kind, amount in rows:
        totals[kind] = Decimal(amount)
    budget = budget_out(month, find_budget(db, user.id, month))
    return {
        "month": month,
        "currency": "CNY",
        "actual_income": money(totals["income"]),
        "actual_expense": money(totals["expense"]),
        "balance": money(totals["income"] - totals["expense"]),
        "planned_income": budget["planned_income"],
        "expense_budget": budget["expense_budget"],
    }
