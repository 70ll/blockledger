from calendar import monthrange
from datetime import date, datetime, timezone
from decimal import Decimal
from zoneinfo import ZoneInfo

from fastapi import APIRouter, HTTPException
from sqlalchemy import select

from app.api.deps import CurrentUser, DbSession
from app.models import Category, Transaction
from app.schemas.ledger import StatisticsOut, validate_month
from app.services.ledger import ZERO, money

router = APIRouter(prefix="/statistics", tags=["statistics"])

MONTH_PATTERN_LEN = len("YYYY-MM")


def parse_period(period: str) -> tuple[str, date, date]:
    """把 YYYY 或 YYYY-MM 解析成本地年份/月份，并返回该区间内的合法边界。"""
    try:
        if len(period) == MONTH_PATTERN_LEN:
            validate_month(period)
            year, month = map(int, period.split("-"))
            return "month", date(year, month, 1), date(year, month, monthrange(year, month)[1])
        validate_month(f"{period}-01")
        year = int(period)
        return "year", date(year, 1, 1), date(year, 12, 31)
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=422, detail="period must be YYYY or YYYY-MM") from exc


def local_bounds(scope: str, start: date, end: date, timezone_name: str) -> tuple[datetime, datetime]:
    try:
        zone = ZoneInfo(timezone_name or "Asia/Shanghai")
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=422, detail="Invalid user timezone") from exc
    start_local = datetime(start.year, start.month, start.day, tzinfo=zone)
    if scope == "year":
        end_local = datetime(end.year + 1, 1, 1, tzinfo=zone)
    else:
        next_month = end.month + 1
        next_year = end.year + (1 if next_month == 13 else 0)
        end_local = datetime(next_year, 1 if next_month == 13 else next_month, 1, tzinfo=zone)
    return (
        start_local.astimezone(timezone.utc).replace(tzinfo=None),
        end_local.astimezone(timezone.utc).replace(tzinfo=None),
    )


def bucket_keys(scope: str, start: date, end: date) -> list[str]:
    if scope == "year":
        return [f"{start.year:04d}-{month:02d}" for month in range(1, 13)]
    return [f"{start.year:04d}-{start.month:02d}-{day:02d}" for day in range(1, end.day + 1)]


def key_for(moment: datetime, zone: ZoneInfo, scope: str) -> str:
    local = moment.replace(tzinfo=timezone.utc).astimezone(zone)
    if scope == "year":
        return f"{local.year:04d}-{local.month:02d}"
    return f"{local.year:04d}-{local.month:02d}-{local.day:02d}"


@router.get("", response_model=StatisticsOut)
def get_statistics(period: str, user: CurrentUser, db: DbSession) -> dict[str, object]:
    scope, start, end = parse_period(period)
    try:
        zone = ZoneInfo(user.timezone or "Asia/Shanghai")
    except (KeyError, ValueError):
        zone = ZoneInfo("Asia/Shanghai")
    start_utc, end_utc = local_bounds(scope, start, end, user.timezone)

    rows = db.execute(
        select(Transaction.occurred_at, Transaction.kind, Transaction.amount, Category.name)
        .join(Category, Category.id == Transaction.category_id)
        .where(
            Transaction.user_id == user.id,
            Transaction.occurred_at >= start_utc,
            Transaction.occurred_at < end_utc,
        )
    ).all()

    keys = bucket_keys(scope, start, end)
    income_by_key: dict[str, Decimal] = {key: ZERO for key in keys}
    expense_by_key: dict[str, Decimal] = {key: ZERO for key in keys}
    category_totals: dict[tuple[str, str], Decimal] = {}
    total_income = ZERO
    total_expense = ZERO

    for occurred_at, kind, amount, category_name in rows:
        key = key_for(occurred_at, zone, scope)
        value = Decimal(amount)
        if kind == "income":
            income_by_key[key] = income_by_key.get(key, ZERO) + value
            total_income += value
        else:
            expense_by_key[key] = expense_by_key.get(key, ZERO) + value
            total_expense += value
        bucket = category_totals.get((kind, category_name), ZERO)
        category_totals[(kind, category_name)] = bucket + value

    categories = [
        {"name": name, "kind": kind, "amount": money(amount)}
        for (kind, name), amount in sorted(category_totals.items(), key=lambda item: item[1], reverse=True)
    ]

    return {
        "period": period,
        "scope": scope,
        "currency": "CNY",
        "totals": {
            "income": money(total_income),
            "expense": money(total_expense),
            "balance": money(total_income - total_expense),
        },
        "buckets": [
            {
                "key": key,
                "income": money(income_by_key.get(key, ZERO)),
                "expense": money(expense_by_key.get(key, ZERO)),
                "balance": money(income_by_key.get(key, ZERO) - expense_by_key.get(key, ZERO)),
            }
            for key in keys
        ],
        "categories": categories,
    }
