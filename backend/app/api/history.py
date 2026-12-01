from datetime import timezone
from decimal import Decimal
from zoneinfo import ZoneInfo

from fastapi import APIRouter
from sqlalchemy import select

from app.api.deps import CurrentUser, DbSession
from app.models import Transaction
from app.schemas.ledger import MonthSummaryOut
from app.services.ledger import ZERO, money

router = APIRouter(prefix="/months", tags=["history"])


@router.get("", response_model=list[MonthSummaryOut])
def list_months(user: CurrentUser, db: DbSession) -> list[dict[str, object]]:
    """按用户时区把账目归到自然月，返回「往期账单」书架用的月份汇总，最新月份在前。"""
    try:
        zone = ZoneInfo(user.timezone or "Asia/Shanghai")
    except (KeyError, ValueError):
        zone = ZoneInfo("Asia/Shanghai")

    rows = db.execute(
        select(Transaction.occurred_at, Transaction.kind, Transaction.amount).where(
            Transaction.user_id == user.id
        )
    ).all()

    buckets: dict[str, dict[str, object]] = {}
    for occurred_at, kind, amount in rows:
        local = occurred_at.replace(tzinfo=timezone.utc).astimezone(zone)
        key = f"{local.year:04d}-{local.month:02d}"
        bucket = buckets.setdefault(key, {"income": ZERO, "expense": ZERO, "count": 0})
        bucket[kind] = bucket[kind] + Decimal(amount)  # type: ignore[operator]
        bucket["count"] = int(bucket["count"]) + 1  # type: ignore[arg-type]

    result: list[dict[str, object]] = []
    for key in sorted(buckets, reverse=True):
        bucket = buckets[key]
        income = bucket["income"]
        expense = bucket["expense"]
        assert isinstance(income, Decimal) and isinstance(expense, Decimal)
        result.append(
            {
                "month": key,
                "transaction_count": bucket["count"],
                "income": money(income),
                "expense": money(expense),
                "balance": money(income - expense),
            }
        )
    return result
