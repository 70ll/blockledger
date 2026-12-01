"""统计接口：按年/按月汇总收支与分类，供统计与图表页使用。"""

from fastapi.testclient import TestClient

PREFIX = "/api/v1"
PASSWORD = "test_password_123"


def register_and_login(client: TestClient, username: str) -> dict[str, str]:
    registered = client.post(f"{PREFIX}/auth/register", json={"username": username, "password": PASSWORD})
    assert registered.status_code == 201, registered.text
    login = client.post(f"{PREFIX}/auth/login", json={"username": username, "password": PASSWORD})
    assert login.status_code == 200, login.text
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def category_id(client: TestClient, headers: dict[str, str], kind: str) -> int:
    response = client.get(f"{PREFIX}/categories", params={"kind": kind}, headers=headers)
    assert response.status_code == 200, response.text
    return response.json()[0]["id"]


def add_transaction(
    client: TestClient, headers: dict[str, str], *, kind: str, amount: str, category: int, occurred_at: str,
) -> None:
    response = client.post(
        f"{PREFIX}/transactions",
        headers=headers,
        json={"kind": kind, "amount": amount, "category_id": category, "occurred_at": occurred_at, "note": None},
    )
    assert response.status_code == 201, response.text


def statistics(client: TestClient, headers: dict[str, str], period: str) -> dict:
    response = client.get(f"{PREFIX}/statistics", params={"period": period}, headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def test_statistics_requires_authentication(client: TestClient) -> None:
    assert client.get(f"{PREFIX}/statistics", params={"period": "2026"}).status_code == 401


def test_invalid_period_is_rejected(client: TestClient) -> None:
    headers = register_and_login(client, "stats_period")
    for period in ("26", "2026-13", "2026-1", "abcd"):
        response = client.get(f"{PREFIX}/statistics", params={"period": period}, headers=headers)
        assert response.status_code == 422, period


def test_year_scope_returns_twelve_buckets_and_category_totals(client: TestClient) -> None:
    headers = register_and_login(client, "stats_year")
    expense = category_id(client, headers, "expense")
    income = category_id(client, headers, "income")

    add_transaction(client, headers, kind="income", amount="5000.00", category=income, occurred_at="2026-01-10T10:00:00+08:00")
    add_transaction(client, headers, kind="income", amount="2000.00", category=income, occurred_at="2026-07-05T10:00:00+08:00")
    add_transaction(client, headers, kind="expense", amount="1200.00", category=expense, occurred_at="2026-01-11T10:00:00+08:00")
    add_transaction(client, headers, kind="expense", amount="300.00", category=expense, occurred_at="2026-07-06T10:00:00+08:00")
    # 北京时间 2027-01-01 00:30 属于 2027 年，不应计入 2026。
    add_transaction(client, headers, kind="expense", amount="999.00", category=expense, occurred_at="2027-01-01T00:30:00+08:00")

    body = statistics(client, headers, "2026")
    assert body["scope"] == "year"
    assert len(body["buckets"]) == 12
    assert body["totals"] == {"income": "7000.00", "expense": "1500.00", "balance": "5500.00"}

    january = body["buckets"][0]
    assert january["key"] == "2026-01"
    assert january["income"] == "5000.00"
    assert january["expense"] == "1200.00"
    assert january["balance"] == "3800.00"
    assert body["buckets"][11]["key"] == "2026-12"
    assert body["buckets"][11]["income"] == "0.00"

    categories = {(item["kind"], item["name"]): item["amount"] for item in body["categories"]}
    assert categories[("income", "工资")] == "7000.00"
    assert categories[("expense", "餐饮")] == "1500.00"
    assert 999 not in {float(item["amount"]) for item in body["categories"]}


def test_month_scope_returns_daily_buckets(client: TestClient) -> None:
    headers = register_and_login(client, "stats_month")
    expense = category_id(client, headers, "expense")

    add_transaction(client, headers, kind="expense", amount="60.00", category=expense, occurred_at="2026-03-01T08:00:00+08:00")
    add_transaction(client, headers, kind="expense", amount="40.00", category=expense, occurred_at="2026-03-01T20:00:00+08:00")
    add_transaction(client, headers, kind="expense", amount="25.50", category=expense, occurred_at="2026-03-15T12:00:00+08:00")

    body = statistics(client, headers, "2026-03")
    assert body["scope"] == "month"
    assert len(body["buckets"]) == 31
    assert body["totals"] == {"income": "0.00", "expense": "125.50", "balance": "-125.50"}
    assert body["buckets"][0] == {
        "key": "2026-03-01", "income": "0.00", "expense": "100.00", "balance": "-100.00",
    }
    assert body["buckets"][14]["expense"] == "25.50"
    assert body["buckets"][30]["expense"] == "0.00"
