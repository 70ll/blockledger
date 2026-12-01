"""Inspect MySQL-dialect Alembic SQL without claiming an online migration."""

from pathlib import Path
import re
import subprocess
import sys


BACKEND = Path(__file__).resolve().parents[1]


def test_offline_migration_has_ledger_tables_and_integrity_constraints() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head", "--sql"],
        cwd=BACKEND,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
        timeout=30,
    )
    assert result.returncode == 0, result.stderr
    sql = re.sub(r"\s+", " ", result.stdout.lower())

    for table in ("users", "categories", "transactions", "monthly_budgets", "auth_sessions", "savings_entries", "savings_goals"):
        assert re.search(rf"create table [`\"]?{table}[`\"]? \(", sql), f"missing {table} table"

    for required in (
        "uq_categories_user_kind_name",
        "fk_transactions_category_owner",
        "ck_transactions_amount_positive",
        "ix_transactions_user_occurred",
        "uq_monthly_budgets_user_month",
        "ix_auth_sessions_user_expires",
        "ck_savings_entries_amount_positive",
        "ix_savings_entries_user_occurred",
        "uq_savings_goals_user",
    ):
        assert required in sql, f"missing integrity constraint/index: {required}"
    for column_or_index in (
        "amount decimal(15, 2) not null",
        "occurred_at_utc datetime not null",
        "month date not null",
        "token_hash varchar(64) not null",
        "create index ix_transactions_user_occurred on transactions (user_id, occurred_at_utc)",
        "constraint uq_monthly_budgets_user_month unique (user_id, month)",
    ):
        assert column_or_index in sql, f"missing model-aligned SQL: {column_or_index}"
    assert "unique (username)" in sql or "unique key" in sql, "username must be unique"
    assert "foreign key" in sql, "user-owned rows must have foreign keys"
    assert "alter table monthly_budgets add column savings_goal decimal(15, 2) not null default '0.00'" in sql
    assert "ck_budgets_savings_goal_nonnegative" in sql
