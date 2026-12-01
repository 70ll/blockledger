"""Add savings entries and a per-user savings goal.

Revision ID: 0004_savings
Revises: 0003_monthly_savings_goal
"""

from alembic import op
import sqlalchemy as sa

revision: str = "0004_savings"
down_revision: str | None = "0003_monthly_savings_goal"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.create_table(
        "savings_entries",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column("user_id", sa.BigInteger(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("kind", sa.String(length=8), nullable=False),
        sa.Column("amount", sa.DECIMAL(15, 2), nullable=False),
        sa.Column("occurred_at_utc", sa.DateTime(), nullable=False),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column("created_at_utc", sa.DateTime(), nullable=False),
        sa.CheckConstraint("kind IN ('deposit', 'withdraw')", name="ck_savings_entries_kind"),
        sa.CheckConstraint("amount > 0", name="ck_savings_entries_amount_positive"),
    )
    op.create_index("ix_savings_entries_user_occurred", "savings_entries", ["user_id", "occurred_at_utc"])

    op.create_table(
        "savings_goals",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column("user_id", sa.BigInteger(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(length=64), nullable=False, server_default="储蓄目标"),
        sa.Column("target_amount", sa.DECIMAL(15, 2), nullable=False, server_default="0.00"),
        sa.Column("created_at_utc", sa.DateTime(), nullable=False),
        sa.Column("updated_at_utc", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("user_id", name="uq_savings_goals_user"),
        sa.CheckConstraint("target_amount >= 0", name="ck_savings_goals_target_nonnegative"),
    )


def downgrade() -> None:
    op.drop_table("savings_goals")
    op.drop_index("ix_savings_entries_user_occurred", table_name="savings_entries")
    op.drop_table("savings_entries")
