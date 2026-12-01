"""Stage-two account and ledger contract through the public FastAPI routes."""

from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, event, func, select
from sqlalchemy.engine import URL
from sqlalchemy.orm import Session, sessionmaker

from app.db.session import Base, get_db
from app.main import app
from app.models import MonthlyBudget


PREFIX = "/api/v1"
PASSWORD = "test_password_123"


def register_and_login(client: TestClient, username: str) -> tuple[dict, dict[str, str]]:
    registered = client.post(
        f"{PREFIX}/auth/register", json={"username": username, "password": PASSWORD}
    )
    assert registered.status_code == 201, registered.text
    user = registered.json()
    assert isinstance(user["id"], int)
    assert user["username"] == username

    login = client.post(
        f"{PREFIX}/auth/login", json={"username": username, "password": PASSWORD}
    )
    assert login.status_code == 200, login.text
    body = login.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
    return user, {"Authorization": f"Bearer {body['access_token']}"}


def first_category(client: TestClient, headers: dict[str, str], kind: str) -> int:
    response = client.get(f"{PREFIX}/categories", params={"kind": kind}, headers=headers)
    assert response.status_code == 200, response.text
    categories = response.json()
    assert categories, f"registration must seed a {kind} category"
    assert all(item["kind"] == kind for item in categories)
    return categories[0]["id"]


def create_transaction(
    client: TestClient,
    headers: dict[str, str],
    *,
    kind: str,
    amount: str,
    category_id: int,
    occurred_at: str = "2026-03-15T12:00:00+08:00",
    note: str = "contract test",
) -> dict:
    response = client.post(
        f"{PREFIX}/transactions",
        headers=headers,
        json={
            "kind": kind,
            "amount": amount,
            "category_id": category_id,
            "occurred_at": occurred_at,
            "note": note,
        },
    )
    assert response.status_code == 201, response.text
    item = response.json()
    assert item["kind"] == kind
    assert item["amount"] == amount
    assert item["category_id"] == category_id
    return item


def summary(client: TestClient, headers: dict[str, str], month: str = "2026-03") -> dict:
    response = client.get(f"{PREFIX}/summary", params={"month": month}, headers=headers)
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["month"] == month
    assert body["currency"] == "CNY"
    return body


def test_register_login_me_and_reject_bad_credentials(client: TestClient) -> None:
    assert client.get(f"{PREFIX}/auth/me").status_code == 401
    user, headers = register_and_login(client, "alice_qa")

    me = client.get(f"{PREFIX}/auth/me", headers=headers)
    assert me.status_code == 200, me.text
    assert me.json() == user

    wrong_password = client.post(
        f"{PREFIX}/auth/login",
        json={"username": "alice_qa", "password": "wrong_password"},
    )
    assert wrong_password.status_code == 401
    assert client.get(f"{PREFIX}/auth/me", headers={"Authorization": "Bearer invalid"}).status_code == 401
    assert client.post(
        f"{PREFIX}/auth/register", json={"username": "alice_qa", "password": PASSWORD}
    ).status_code in {400, 409, 422}


def test_users_cannot_read_or_mutate_other_users_data(client: TestClient) -> None:
    _, alice = register_and_login(client, "alice_qa")
    _, bob = register_and_login(client, "bob_qa")
    alice_category = first_category(client, alice, "expense")
    bob_category = first_category(client, bob, "expense")
    assert alice_category != bob_category

    alice_categories = client.get(f"{PREFIX}/categories", headers=alice).json()
    assert bob_category not in {category["id"] for category in alice_categories}

    foreign_category = client.post(
        f"{PREFIX}/transactions",
        headers=alice,
        json={
            "kind": "expense",
            "amount": "12.00",
            "category_id": bob_category,
            "occurred_at": "2026-03-15T12:00:00+08:00",
        },
    )
    assert 400 <= foreign_category.status_code < 500, foreign_category.text

    bob_item = create_transaction(
        client, bob, kind="expense", amount="12.00", category_id=bob_category
    )
    item_id = bob_item["id"]
    alice_list = client.get(f"{PREFIX}/transactions", params={"month": "2026-03"}, headers=alice)
    assert alice_list.status_code == 200, alice_list.text
    assert item_id not in {item["id"] for item in alice_list.json()}
    assert client.get(f"{PREFIX}/transactions/{item_id}", headers=alice).status_code == 404
    assert client.patch(
        f"{PREFIX}/transactions/{item_id}", headers=alice, json={"amount": "1.00"}
    ).status_code == 404
    assert client.delete(f"{PREFIX}/transactions/{item_id}", headers=alice).status_code == 404
    assert client.get(f"{PREFIX}/transactions/{item_id}", headers=bob).status_code == 200
    assert summary(client, alice)["actual_expense"] == "0.00"
    assert alice_category in {item["id"] for item in alice_categories}


def test_income_expense_crud_and_decimal_summary(client: TestClient) -> None:
    _, headers = register_and_login(client, "ledger_qa")
    income_category = first_category(client, headers, "income")
    expense_category = first_category(client, headers, "expense")
    income_a = create_transaction(
        client, headers, kind="income", amount="0.10", category_id=income_category
    )
    create_transaction(
        client, headers, kind="income", amount="0.20", category_id=income_category
    )
    expense = create_transaction(
        client, headers, kind="expense", amount="0.03", category_id=expense_category
    )

    initial = summary(client, headers)
    assert initial["actual_income"] == "0.30"
    assert initial["actual_expense"] == "0.03"
    assert initial["balance"] == "0.27"
    assert Decimal(initial["balance"]) == Decimal("0.27")

    detail = client.get(f"{PREFIX}/transactions/{income_a['id']}", headers=headers)
    assert detail.status_code == 200, detail.text
    assert detail.json()["amount"] == "0.10"
    updated = client.patch(
        f"{PREFIX}/transactions/{income_a['id']}",
        headers=headers,
        json={"amount": "0.40", "note": "corrected"},
    )
    assert updated.status_code == 200, updated.text
    assert updated.json()["amount"] == "0.40"
    assert updated.json()["note"] == "corrected"
    assert summary(client, headers)["actual_income"] == "0.60"
    assert summary(client, headers)["balance"] == "0.57"

    deleted = client.delete(f"{PREFIX}/transactions/{expense['id']}", headers=headers)
    assert deleted.status_code == 204, deleted.text
    assert client.get(f"{PREFIX}/transactions/{expense['id']}", headers=headers).status_code == 404
    after_delete = summary(client, headers)
    assert after_delete["actual_expense"] == "0.00"
    assert after_delete["balance"] == "0.60"


def test_planned_income_is_separate_from_actual_income(client: TestClient) -> None:
    _, headers = register_and_login(client, "budget_qa")
    put = client.put(
        f"{PREFIX}/budgets/2026-03",
        headers=headers,
        json={"planned_income": "1000.00", "expense_budget": "400.00"},
    )
    assert put.status_code == 200, put.text
    assert put.json() == {
        "month": "2026-03", "planned_income": "1000.00", "expense_budget": "400.00",
        "savings_goal": "0.00",
    }
    empty = summary(client, headers)
    assert empty["planned_income"] == "1000.00"
    assert empty["expense_budget"] == "400.00"
    assert empty["actual_income"] == "0.00"
    assert empty["actual_expense"] == "0.00"
    assert empty["balance"] == "0.00"

    income_category = first_category(client, headers, "income")
    expense_category = first_category(client, headers, "expense")
    create_transaction(client, headers, kind="income", amount="250.00", category_id=income_category)
    create_transaction(client, headers, kind="expense", amount="30.00", category_id=expense_category)
    changed = summary(client, headers)
    assert changed["planned_income"] == "1000.00"
    assert changed["actual_income"] == "250.00"
    assert changed["actual_expense"] == "30.00"
    assert changed["balance"] == "220.00"


def test_budget_upsert_is_unique_per_user_and_month(client: TestClient, db_engine: Engine) -> None:
    _, alice = register_and_login(client, "alice_qa")
    _, bob = register_and_login(client, "bob_qa")

    for planned, expense in [("100.00", "30.00"), ("120.00", "45.00")]:
        response = client.put(
            f"{PREFIX}/budgets/2026-03",
            headers=alice,
            json={"planned_income": planned, "expense_budget": expense},
        )
        assert response.status_code == 200, response.text
    alice_budget = client.get(f"{PREFIX}/budgets/2026-03", headers=alice)
    assert alice_budget.status_code == 200, alice_budget.text
    assert alice_budget.json() == {
        "month": "2026-03", "planned_income": "120.00", "expense_budget": "45.00",
        "savings_goal": "0.00",
    }
    bob_empty = client.get(f"{PREFIX}/budgets/2026-03", headers=bob)
    assert bob_empty.status_code == 200, bob_empty.text
    assert bob_empty.json()["planned_income"] == "0.00"
    assert bob_empty.json()["expense_budget"] == "0.00"
    assert bob_empty.json()["savings_goal"] == "0.00"

    with db_engine.connect() as connection:
        assert connection.execute(
            select(func.count()).select_from(MonthlyBudget).where(
                MonthlyBudget.month == date(2026, 3, 1)
            ),
        ).scalar_one() == 1

    bob_put = client.put(
        f"{PREFIX}/budgets/2026-03",
        headers=bob,
        json={"planned_income": "900.00", "expense_budget": "300.00"},
    )
    assert bob_put.status_code == 200, bob_put.text
    assert client.get(f"{PREFIX}/budgets/2026-03", headers=alice).json()["planned_income"] == "120.00"
    with db_engine.connect() as connection:
        assert connection.execute(
            select(func.count()).select_from(MonthlyBudget).where(
                MonthlyBudget.month == date(2026, 3, 1)
            ),
        ).scalar_one() == 2


def test_savings_goal_persists_without_changing_balance_or_legacy_budget_updates(client: TestClient) -> None:
    _, alice = register_and_login(client, "savings_goal_qa")
    _, bob = register_and_login(client, "savings_goal_bob")
    created = client.put(
        f"{PREFIX}/budgets/2026-03",
        headers=alice,
        json={"planned_income": "1000.00", "expense_budget": "300.00", "savings_goal": "125.50"},
    )
    assert created.status_code == 200, created.text
    assert created.json()["savings_goal"] == "125.50"
    assert client.get(f"{PREFIX}/budgets/2026-03", headers=alice).json()["savings_goal"] == "125.50"
    assert client.get(f"{PREFIX}/budgets/2026-03", headers=bob).json()["savings_goal"] == "0.00"
    assert client.get(f"{PREFIX}/budgets/2026-04", headers=alice).json()["savings_goal"] == "0.00"

    legacy = client.put(
        f"{PREFIX}/budgets/2026-03",
        headers=alice,
        json={"planned_income": "900.00", "expense_budget": "250.00"},
    )
    assert legacy.status_code == 200, legacy.text
    assert legacy.json()["savings_goal"] == "125.50"
    assert summary(client, alice)["balance"] == "0.00"

    for invalid in ("-1.00", "1.001", "NaN", None):
        bad = client.put(
            f"{PREFIX}/budgets/2026-03",
            headers=alice,
            json={"planned_income": "900.00", "expense_budget": "250.00", "savings_goal": invalid},
        )
        assert bad.status_code == 422, (invalid, bad.text)
    assert client.get(f"{PREFIX}/budgets/2026-03", headers=alice).json()["savings_goal"] == "125.50"


def test_invalid_amounts_are_rejected_without_mutating_summary(client: TestClient) -> None:
    _, headers = register_and_login(client, "amount_qa")
    category_id = first_category(client, headers, "expense")
    for invalid in ("0.00", "-1.00", "1.001", "not-a-number", "NaN", "Infinity"):
        response = client.post(
            f"{PREFIX}/transactions",
            headers=headers,
            json={"kind": "expense", "amount": invalid, "category_id": category_id},
        )
        assert response.status_code == 422, (invalid, response.text)
    bad_budget = client.put(
        f"{PREFIX}/budgets/2026-03",
        headers=headers,
        json={"planned_income": "-1.00", "expense_budget": "10.00"},
    )
    assert bad_budget.status_code == 422, bad_budget.text
    valid = create_transaction(
        client, headers, kind="expense", amount="1.00", category_id=category_id
    )
    bad_update = client.patch(
        f"{PREFIX}/transactions/{valid['id']}", headers=headers, json={"amount": "0.001"}
    )
    assert bad_update.status_code == 422, bad_update.text
    assert client.get(f"{PREFIX}/transactions/{valid['id']}", headers=headers).json()["amount"] == "1.00"
    naive_time = client.patch(
        f"{PREFIX}/transactions/{valid['id']}",
        headers=headers,
        json={"occurred_at": "2026-03-15T12:00:00"},
    )
    assert naive_time.status_code == 422, naive_time.text
    assert summary(client, headers)["actual_expense"] == "1.00"
    assert summary(client, headers)["planned_income"] == "0.00"


def test_shanghai_month_boundary_uses_local_calendar_month(client: TestClient) -> None:
    _, headers = register_and_login(client, "timezone_qa")
    category_id = first_category(client, headers, "income")
    item = create_transaction(
        client,
        headers,
        kind="income",
        amount="8.00",
        category_id=category_id,
        occurred_at="2026-03-01T00:30:00+08:00",
    )
    parsed = datetime.fromisoformat(item["occurred_at"].replace("Z", "+00:00"))
    assert parsed.astimezone(timezone.utc) == datetime(2026, 2, 28, 16, 30, tzinfo=timezone.utc)
    assert item["occurred_at"].endswith("Z")

    march = client.get(f"{PREFIX}/transactions", params={"month": "2026-03"}, headers=headers)
    february = client.get(f"{PREFIX}/transactions", params={"month": "2026-02"}, headers=headers)
    assert march.status_code == february.status_code == 200
    assert item["id"] in {row["id"] for row in march.json()}
    assert item["id"] not in {row["id"] for row in february.json()}
    assert summary(client, headers, "2026-03")["actual_income"] == "8.00"
    assert summary(client, headers, "2026-02")["actual_income"] == "0.00"

    moved = client.patch(
        f"{PREFIX}/transactions/{item['id']}",
        headers=headers,
        json={"occurred_at": "2026-04-01T00:30:00+08:00"},
    )
    assert moved.status_code == 200, moved.text
    assert summary(client, headers, "2026-03")["actual_income"] == "0.00"
    assert summary(client, headers, "2026-04")["actual_income"] == "8.00"


def test_ledger_persists_across_new_sqlite_engine_and_client(tmp_path: Path) -> None:
    """Proves disk-backed SQLite reread, not MySQL durability."""
    database_path = tmp_path / "ledger.sqlite"

    def new_engine() -> Engine:
        engine = create_engine(
            URL.create("sqlite+pysqlite", database=str(database_path)),
            connect_args={"check_same_thread": False},
        )

        @event.listens_for(engine, "connect")
        def enable_foreign_keys(dbapi_connection: object, _record: object) -> None:
            cursor = dbapi_connection.cursor()  # type: ignore[attr-defined]
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

        return engine

    def use_engine(engine: Engine) -> None:
        sessions = sessionmaker(bind=engine, class_=Session, expire_on_commit=False)

        def test_session():
            with sessions() as session:
                yield session

        app.dependency_overrides[get_db] = test_session

    first_engine = new_engine()
    Base.metadata.create_all(first_engine)
    try:
        use_engine(first_engine)
        with TestClient(app) as first_client:
            user, headers = register_and_login(first_client, "persist_qa")
            category_id = first_category(first_client, headers, "income")
            item = create_transaction(
                first_client,
                headers,
                kind="income",
                amount="47.25",
                category_id=category_id,
            )
            assert summary(first_client, headers)["balance"] == "47.25"
    finally:
        app.dependency_overrides.pop(get_db, None)
        first_engine.dispose()

    second_engine = new_engine()
    try:
        use_engine(second_engine)
        with TestClient(app) as second_client:
            me = second_client.get(f"{PREFIX}/auth/me", headers=headers)
            assert me.status_code == 200, me.text
            assert me.json() == user
            detail = second_client.get(f"{PREFIX}/transactions/{item['id']}", headers=headers)
            assert detail.status_code == 200, detail.text
            assert detail.json()["amount"] == "47.25"
            assert summary(second_client, headers)["balance"] == "47.25"
    finally:
        app.dependency_overrides.pop(get_db, None)
        second_engine.dispose()
