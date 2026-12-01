from datetime import date, datetime, timezone
from decimal import Decimal
from zoneinfo import ZoneInfo

from fastapi import HTTPException

from app.models.ledger import MonthlyBudget, Transaction
from app.schemas.ledger import validate_month

ZERO = Decimal("0.00")


def month_start_date(month: str) -> date:
    try:
        validate_month(month)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    year, month_number = map(int, month.split("-"))
    return date(year, month_number, 1)


def month_bounds(month: str, user_timezone: str = "Asia/Shanghai") -> tuple[datetime, datetime]:
    month_date = month_start_date(month)
    year, month_number = month_date.year, month_date.month
    try:
        zone = ZoneInfo(user_timezone)
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=422, detail="Invalid user timezone") from exc
    start_local = datetime(year, month_number, 1, tzinfo=zone)
    if month_number == 12:
        if year == 9999:
            raise HTTPException(status_code=422, detail="month is out of range")
        end_local = datetime(year + 1, 1, 1, tzinfo=zone)
    else:
        end_local = datetime(year, month_number + 1, 1, tzinfo=zone)
    return (
        start_local.astimezone(timezone.utc).replace(tzinfo=None),
        end_local.astimezone(timezone.utc).replace(tzinfo=None),
    )


def to_db_utc(value: datetime | None) -> datetime:
    if value is None:
        value = datetime.now(timezone.utc)
    return value.astimezone(timezone.utc).replace(tzinfo=None)


def utc_iso(value: datetime) -> str:
    return value.replace(tzinfo=timezone.utc).isoformat().replace("+00:00", "Z")


def money(value: Decimal) -> str:
    return format(value, ".2f")


def transaction_out(item: Transaction) -> dict[str, object]:
    return {
        "id": item.id,
        "kind": item.kind,
        "amount": money(item.amount),
        "category_id": item.category_id,
        "occurred_at": utc_iso(item.occurred_at),
        "note": item.note,
    }


def budget_out(month: str, budget: MonthlyBudget | None) -> dict[str, str]:
    return {
        "month": month,
        "planned_income": money(budget.planned_income) if budget else "0.00",
        "expense_budget": money(budget.expense_budget) if budget else "0.00",
        "savings_goal": money(budget.savings_goal) if budget else "0.00",
    }
