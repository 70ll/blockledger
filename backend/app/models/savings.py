from datetime import datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, DECIMAL, ForeignKey, Index, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base
from app.models.ledger import BIG_ID, utc_now_naive


class SavingsEntry(Base):
    """储蓄流水：存入 / 取出属于内部资金划转，不计入普通收入或支出。"""

    __tablename__ = "savings_entries"
    __table_args__ = (
        CheckConstraint("kind IN ('deposit', 'withdraw')", name="ck_savings_entries_kind"),
        CheckConstraint("amount > 0", name="ck_savings_entries_amount_positive"),
        Index("ix_savings_entries_user_occurred", "user_id", "occurred_at_utc"),
    )

    id: Mapped[int] = mapped_column(BIG_ID, primary_key=True)
    user_id: Mapped[int] = mapped_column(BIG_ID, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    kind: Mapped[str] = mapped_column(String(8), nullable=False)
    amount: Mapped[Decimal] = mapped_column(DECIMAL(15, 2), nullable=False)
    occurred_at: Mapped[datetime] = mapped_column("occurred_at_utc", DateTime, nullable=False)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column("created_at_utc", DateTime, nullable=False, default=utc_now_naive)


class SavingsGoal(Base):
    """每个用户一个储蓄目标：名称 + 目标金额。"""

    __tablename__ = "savings_goals"
    __table_args__ = (
        UniqueConstraint("user_id", name="uq_savings_goals_user"),
        CheckConstraint("target_amount >= 0", name="ck_savings_goals_target_nonnegative"),
    )

    id: Mapped[int] = mapped_column(BIG_ID, primary_key=True)
    user_id: Mapped[int] = mapped_column(BIG_ID, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(64), nullable=False, default="储蓄目标", server_default="储蓄目标")
    target_amount: Mapped[Decimal] = mapped_column(
        DECIMAL(15, 2), nullable=False, default=Decimal("0.00"), server_default="0.00"
    )
    created_at: Mapped[datetime] = mapped_column("created_at_utc", DateTime, nullable=False, default=utc_now_naive)
    updated_at: Mapped[datetime] = mapped_column(
        "updated_at_utc", DateTime, nullable=False, default=utc_now_naive, onupdate=utc_now_naive
    )
