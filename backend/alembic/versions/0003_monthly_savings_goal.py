"""Add a monthly savings goal to existing budgets.

Revision ID: 0003_monthly_savings_goal
Revises: 0002_ledger_core
"""

from alembic import op
import sqlalchemy as sa

revision: str = "0003_monthly_savings_goal"
down_revision: str | None = "0002_ledger_core"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.add_column(
        "monthly_budgets",
        sa.Column("savings_goal", sa.DECIMAL(15, 2), nullable=False, server_default="0.00"),
    )
    op.create_check_constraint(
        "ck_budgets_savings_goal_nonnegative", "monthly_budgets", "savings_goal >= 0"
    )


def downgrade() -> None:
    op.drop_constraint(
        "ck_budgets_savings_goal_nonnegative", "monthly_budgets", type_="check"
    )
    op.drop_column("monthly_budgets", "savings_goal")
