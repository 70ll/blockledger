from decimal import Decimal

from fastapi import APIRouter
from sqlalchemy import select

from app.api.deps import CurrentUser, DbSession
from app.models import MonthlyBudget
from app.schemas.ledger import BudgetInput, BudgetOut
from app.services.ledger import budget_out, month_start_date

router = APIRouter(prefix="/budgets", tags=["budgets"])


def find_budget(db: DbSession, user_id: int, month: str) -> MonthlyBudget | None:
    return db.scalar(select(MonthlyBudget).where(MonthlyBudget.user_id == user_id, MonthlyBudget.month == month_start_date(month)))


@router.get("/{month}", response_model=BudgetOut)
def get_budget(month: str, user: CurrentUser, db: DbSession) -> dict[str, str]:
    month_start_date(month)
    return budget_out(month, find_budget(db, user.id, month))


@router.put("/{month}", response_model=BudgetOut)
def put_budget(month: str, body: BudgetInput, user: CurrentUser, db: DbSession) -> dict[str, str]:
    month_date = month_start_date(month)
    budget = find_budget(db, user.id, month)
    if budget is None:
        budget = MonthlyBudget(user_id=user.id, month=month_date)
        db.add(budget)
    budget.planned_income = Decimal(body.planned_income)
    budget.expense_budget = Decimal(body.expense_budget)
    if body.savings_goal is not None:
        budget.savings_goal = Decimal(body.savings_goal)
    db.commit()
    db.refresh(budget)
    return budget_out(month, budget)
