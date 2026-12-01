import re
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, field_validator

Kind = Literal["income", "expense"]
MONEY_PATTERN = re.compile(r"^(?:0|[1-9][0-9]{0,12})\.[0-9]{2}$")
MONTH_PATTERN = re.compile(r"^[0-9]{4}-(?:0[1-9]|1[0-2])$")


def normalize_money(value: object, *, positive: bool) -> str:
    if not isinstance(value, str) or not MONEY_PATTERN.fullmatch(value):
        raise ValueError("amount must be a decimal string with exactly two fractional digits")
    amount = Decimal(value)
    if positive and amount <= 0:
        raise ValueError("amount must be greater than zero")
    return format(amount, ".2f")


def validate_month(month: str) -> str:
    if not MONTH_PATTERN.fullmatch(month) or month.startswith("0000"):
        raise ValueError("month must use YYYY-MM")
    return month


def validate_aware_datetime(value: datetime | None) -> datetime | None:
    if value is not None and (value.tzinfo is None or value.utcoffset() is None):
        raise ValueError("occurred_at must include a timezone offset")
    return value


class RegisterInput(BaseModel):
    username: str = Field(min_length=3, max_length=64, pattern=r"^[A-Za-z0-9_]+$")
    password: str = Field(min_length=8, max_length=128)

    @field_validator("username")
    @classmethod
    def normalize_username(cls, value: str) -> str:
        return value.lower()


class LoginInput(BaseModel):
    username: str
    password: str


class UserOut(BaseModel):
    id: int
    username: str


class TokenOut(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"


class CategoryOut(BaseModel):
    id: int
    name: str
    kind: Kind


class TransactionCreate(BaseModel):
    kind: Kind
    amount: str
    category_id: int = Field(gt=0)
    occurred_at: datetime | None = None
    note: str | None = Field(default=None, max_length=500)

    @field_validator("amount", mode="before")
    @classmethod
    def validate_amount(cls, value: object) -> str:
        return normalize_money(value, positive=True)

    @field_validator("occurred_at", mode="before")
    @classmethod
    def require_iso_string(cls, value: object) -> object:
        if value is not None and not isinstance(value, str):
            raise ValueError("occurred_at must be an ISO 8601 string")
        return value

    @field_validator("occurred_at")
    @classmethod
    def validate_time(cls, value: datetime | None) -> datetime | None:
        return validate_aware_datetime(value)


class TransactionUpdate(BaseModel):
    kind: Kind | None = None
    amount: str | None = None
    category_id: int | None = Field(default=None, gt=0)
    occurred_at: datetime | None = None
    note: str | None = Field(default=None, max_length=500)

    @field_validator("amount", mode="before")
    @classmethod
    def validate_amount(cls, value: object) -> str:
        if value is None:
            raise ValueError("amount cannot be null")
        return normalize_money(value, positive=True)

    @field_validator("occurred_at", mode="before")
    @classmethod
    def require_iso_string(cls, value: object) -> object:
        if value is not None and not isinstance(value, str):
            raise ValueError("occurred_at must be an ISO 8601 string")
        return value

    @field_validator("occurred_at")
    @classmethod
    def validate_time(cls, value: datetime | None) -> datetime | None:
        return validate_aware_datetime(value)


class TransactionOut(BaseModel):
    id: int
    kind: Kind
    amount: str
    category_id: int
    occurred_at: str
    note: str | None


class BudgetInput(BaseModel):
    planned_income: str
    expense_budget: str
    savings_goal: str | None = None

    @field_validator("planned_income", "expense_budget", mode="before")
    @classmethod
    def validate_amount(cls, value: object) -> str:
        return normalize_money(value, positive=False)

    @field_validator("savings_goal", mode="before")
    @classmethod
    def validate_savings_goal(cls, value: object) -> str:
        return normalize_money(value, positive=False)


class BudgetOut(BaseModel):
    month: str
    planned_income: str
    expense_budget: str
    savings_goal: str


class SummaryOut(BaseModel):
    month: str
    currency: Literal["CNY"] = "CNY"
    actual_income: str
    actual_expense: str
    balance: str
    planned_income: str
    expense_budget: str


class AchievementStatsOut(BaseModel):
    currency: Literal["CNY"] = "CNY"
    transaction_count: int
    active_days: int
    current_streak_days: int
    longest_streak_days: int
    months_with_records: int
    budget_months: int
    on_budget_streak_months: int
    balanced_months: int
    savings_total: str
    savings_supported: bool
    savings_goal_completed: bool = False


class StatisticsTotalsOut(BaseModel):
    income: str
    expense: str
    balance: str


class StatisticsBucketOut(BaseModel):
    key: str
    income: str
    expense: str
    balance: str


class StatisticsCategoryOut(BaseModel):
    name: str
    kind: Kind
    amount: str


class StatisticsOut(BaseModel):
    period: str
    scope: Literal["year", "month"]
    currency: Literal["CNY"] = "CNY"
    totals: StatisticsTotalsOut
    buckets: list[StatisticsBucketOut]
    categories: list[StatisticsCategoryOut]


class SavingsEntryOut(BaseModel):
    id: int
    kind: Literal["deposit", "withdraw"]
    amount: str
    occurred_at: datetime
    note: str | None = None


class SavingsGoalOut(BaseModel):
    name: str
    target_amount: str


class SavingsSummaryOut(BaseModel):
    currency: Literal["CNY"] = "CNY"
    balance: str
    total_deposited: str
    total_withdrawn: str
    goal: SavingsGoalOut | None = None
    entries: list[SavingsEntryOut]


class SavingsEntryInput(BaseModel):
    amount: str
    note: str | None = Field(default=None, max_length=120)
    occurred_at: datetime | None = None

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, value: str) -> str:
        return normalize_money(value, positive=True)

    @field_validator("occurred_at")
    @classmethod
    def validate_occurred_at(cls, value: datetime | None) -> datetime | None:
        return validate_aware_datetime(value)


class SavingsGoalInput(BaseModel):
    name: str = Field(default="储蓄目标", min_length=1, max_length=64)
    target_amount: str

    @field_validator("target_amount")
    @classmethod
    def validate_target(cls, value: str) -> str:
        return normalize_money(value, positive=False)

class MonthSummaryOut(BaseModel):
    month: str
    transaction_count: int
    income: str
    expense: str
    balance: str