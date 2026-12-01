"""成就统计接口：按认证用户汇总账目事实，供成就页推导解锁状态。"""

from fastapi.testclient import TestClient

PREFIX = "/api/v1"
PASSWORD = "test_password_123"


def register_and_login(client: TestClient, username: str) -> dict[str, str]:
    registered = client.post(
        f"{PREFIX}/auth/register", json={"username": username, "password": PASSWORD}
    )
    assert registered.status_code == 201, registered.text
    login = client.post(f"{PREFIX}/auth/login", json={"username": username, "password": PASSWORD})
    assert login.status_code == 200, login.text
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def category_id(client: TestClient, headers: dict[str, str], kind: str) -> int:
    response = client.get(f"{PREFIX}/categories", params={"kind": kind}, headers=headers)
    assert response.status_code == 200, response.text
    return response.json()[0]["id"]


def add_transaction(
    client: TestClient,
    headers: dict[str, str],
    *,
    kind: str,
    amount: str,
    category: int,
    occurred_at: str,
) -> None:
    response = client.post(
        f"{PREFIX}/transactions",
        headers=headers,
        json={
            "kind": kind,
            "amount": amount,
            "category_id": category,
            "occurred_at": occurred_at,
            "note": None,
        },
    )
    assert response.status_code == 201, response.text


def stats(client: TestClient, headers: dict[str, str]) -> dict:
    response = client.get(f"{PREFIX}/achievements/stats", headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def test_stats_requires_authentication(client: TestClient) -> None:
    assert client.get(f"{PREFIX}/achievements/stats").status_code == 401


def test_new_account_has_empty_progress(client: TestClient) -> None:
    headers = register_and_login(client, "stats_empty")
    body = stats(client, headers)
    assert body == {
        "currency": "CNY",
        "transaction_count": 0,
        "active_days": 0,
        "current_streak_days": 0,
        "longest_streak_days": 0,
        "months_with_records": 0,
        "budget_months": 0,
        "on_budget_streak_months": 0,
        "balanced_months": 0,
        "savings_total": "0.00",
        "savings_supported": True,
        "savings_goal_completed": False,
    }


def test_counts_streaks_and_months_in_user_timezone(client: TestClient) -> None:
    headers = register_and_login(client, "stats_records")
    expense = category_id(client, headers, "expense")
    income = category_id(client, headers, "income")

    # 北京时间 3 月 1/2/3/5 日与 4 月 1 日；UTC 下跨日，验证按用户时区归日。
    for day in ("2026-03-01", "2026-03-02", "2026-03-03", "2026-03-05", "2026-04-01"):
        add_transaction(
            client, headers, kind="expense", amount="10.00", category=expense,
            occurred_at=f"{day}T01:30:00+08:00",
        )
    add_transaction(
        client, headers, kind="income", amount="100.00", category=income,
        occurred_at="2026-03-02T20:00:00+08:00",
    )

    body = stats(client, headers)
    assert body["transaction_count"] == 6
    assert body["active_days"] == 5
    assert body["current_streak_days"] == 1
    assert body["longest_streak_days"] == 3
    assert body["months_with_records"] == 2
    # 3 月收入 100、支出 30 → 结余非负；4 月只有支出 → 不算平衡月。
    assert body["balanced_months"] == 1


def test_budget_months_and_on_budget_streak(client: TestClient) -> None:
    headers = register_and_login(client, "stats_budget")
    expense = category_id(client, headers, "expense")

    for month, amount in (("2026-01", "50.00"), ("2026-02", "80.00"), ("2026-03", "20.00")):
        saved = client.put(
            f"{PREFIX}/budgets/{month}",
            headers=headers,
            json={"planned_income": "0.00", "expense_budget": "100.00", "savings_goal": "0.00"},
        )
        assert saved.status_code == 200, saved.text
        add_transaction(
            client, headers, kind="expense", amount=amount, category=expense,
            occurred_at=f"{month}-10T12:00:00+08:00",
        )

    body = stats(client, headers)
    assert body["budget_months"] == 3
    assert body["on_budget_streak_months"] == 3

    # 4 月超预算会打断连续记录。
    client.put(
        f"{PREFIX}/budgets/2026-04",
        headers=headers,
        json={"planned_income": "0.00", "expense_budget": "100.00", "savings_goal": "0.00"},
    )
    add_transaction(
        client, headers, kind="expense", amount="150.00", category=expense,
        occurred_at="2026-04-10T12:00:00+08:00",
    )
    body = stats(client, headers)
    assert body["budget_months"] == 4
    assert body["on_budget_streak_months"] == 0
