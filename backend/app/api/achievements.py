from datetime import date, datetime, timezone
from decimal import Decimal

from fastapi import APIRouter
from sqlalchemy import select
from zoneinfo import ZoneInfo

from app.api.deps import CurrentUser, DbSession
from app.models import MonthlyBudget, SavingsEntry, SavingsGoal, Transaction
from app.schemas.ledger import AchievementStatsOut
from app.services.ledger import ZERO, money

router = APIRouter(prefix="/achievements", tags=["achievements"])


def local_date(value: datetime, zone: ZoneInfo) -> date:
    return value.replace(tzinfo=timezone.utc).astimezone(zone).date()


def month_key(value: date) -> str:
    return f"{value.year:04d}-{value.month:02d}"


def streak_lengths(days: list[date]) -> tuple[int, int]:
    """返回（当前连续天数，最长连续天数）；当前连续从最近一个有记账的日期往前数。"""
    if not days:
        return 0, 0
    ordered = sorted(set(days))
    longest = 1
    run = 1
    for previous, current in zip(ordered, ordered[1:]):
        run = run + 1 if (current - previous).days == 1 else 1
        longest = max(longest, run)
    reversed_days = list(reversed(ordered))
    current_streak = 1
    for index in range(1, len(reversed_days)):
        if (reversed_days[index - 1] - reversed_days[index]).days == 1:
            current_streak += 1
        else:
            break
    return current_streak, longest


def consecutive_month_streak(months: list[str]) -> int:
    """从最近一个有预算且未超支的月份往前数连续月份数。"""
    if not months:
        return 0
    ordered = sorted(set(months))
    reversed_months = list(reversed(ordered))
    streak = 1
    for index in range(1, len(reversed_months)):
        previous_year, previous_month = map(int, reversed_months[index - 1].split("-"))
        current_year, current_month = map(int, reversed_months[index].split("-"))
        step = (previous_year * 12 + previous_month) - (current_year * 12 + current_month)
        if step != 1:
            break
        streak += 1
    return streak


@router.get("/stats", response_model=AchievementStatsOut)
def get_achievement_stats(user: CurrentUser, db: DbSession) -> dict[str, object]:
    """按认证用户汇总成就所需的账目与储蓄事实。"""
    try:
        zone = ZoneInfo(user.timezone or "Asia/Shanghai")
    except (KeyError, ValueError):
        zone = ZoneInfo("Asia/Shanghai")

    rows = db.execute(
        select(Transaction.occurred_at, Transaction.kind, Transaction.amount).where(
            Transaction.user_id == user.id
        )
    ).all()

    days = [local_date(occurred_at, zone) for occurred_at, _kind, _amount in rows]
    current_streak, longest_streak = streak_lengths(days)

    month_income: dict[str, Decimal] = {}
    month_expense: dict[str, Decimal] = {}
    for occurred_at, kind, amount in rows:
        key = month_key(local_date(occurred_at, zone))
        bucket = month_income if kind == "income" else month_expense
        bucket[key] = bucket.get(key, ZERO) + Decimal(amount)

    months_with_records = sorted({month_key(day) for day in days})
    balanced_months = [
        key
        for key in months_with_records
        if month_income.get(key, ZERO) - month_expense.get(key, ZERO) >= ZERO
    ]

    budgets = db.scalars(
        select(MonthlyBudget).where(MonthlyBudget.user_id == user.id)
    ).all()
    configured = [
        budget
        for budget in budgets
        if budget.planned_income > ZERO or budget.expense_budget > ZERO or budget.savings_goal > ZERO
    ]
    on_budget_months = [
        month_key(budget.month)
        for budget in configured
        if budget.expense_budget > ZERO
        and month_expense.get(month_key(budget.month), ZERO) <= budget.expense_budget
    ]
    latest_budget_month = max((month_key(budget.month) for budget in configured), default=None)
    # 只统计「一直到最近一个有预算的月份都没有超支」的连续记录；最近一个月超支即中断。
    on_budget_streak = (
        consecutive_month_streak(on_budget_months)
        if latest_budget_month is not None and latest_budget_month in on_budget_months
        else 0
    )

    savings_rows = db.execute(
        select(SavingsEntry.kind, SavingsEntry.amount).where(SavingsEntry.user_id == user.id)
    ).all()
    savings_balance = ZERO
    for kind, amount in savings_rows:
        savings_balance += Decimal(amount) if kind == "deposit" else -Decimal(amount)
    goal = db.scalar(select(SavingsGoal).where(SavingsGoal.user_id == user.id))
    goal_completed = goal is not None and goal.target_amount > ZERO and savings_balance >= goal.target_amount

    return {
        "currency": "CNY",
        "transaction_count": len(rows),
        "active_days": len(set(days)),
        "current_streak_days": current_streak,
        "longest_streak_days": longest_streak,
        "months_with_records": len(months_with_records),
        "budget_months": len(configured),
        "on_budget_streak_months": on_budget_streak,
        "balanced_months": len(balanced_months),
        "savings_total": money(savings_balance),
        "savings_supported": True,
        "savings_goal_completed": goal_completed,
    }
