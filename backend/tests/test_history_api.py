"""往期账单书架：按自然月汇总账目，供书籍排布与点击查看使用。"""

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


def add(client: TestClient, headers: dict[str, str], kind: str, amount: str, occurred_at: str) -> None:
    response = client.post(
        f"{PREFIX}/transactions",
        headers=headers,
        json={
            "kind": kind,
            "amount": amount,
            "category_id": category_id(client, headers, kind),
            "occurred_at": occurred_at,
            "note": None,
        },
    )
    assert response.status_code == 201, response.text


def months(client: TestClient, headers: dict[str, str]) -> list[dict]:
    response = client.get(f"{PREFIX}/months", headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def test_months_requires_authentication(client: TestClient) -> None:
    assert client.get(f"{PREFIX}/months").status_code == 401


def test_months_empty_for_new_account(client: TestClient) -> None:
    headers = register_and_login(client, "history_empty")
    assert months(client, headers) == []


def test_months_aggregate_and_sort_descending(client: TestClient) -> None:
    headers = register_and_login(client, "history_months")
    add(client, headers, "income", "3000.00", "2026-01-05T10:00:00+08:00")
    add(client, headers, "expense", "1200.00", "2026-01-20T10:00:00+08:00")
    add(client, headers, "expense", "300.00", "2026-01-21T10:00:00+08:00")
    add(client, headers, "income", "200.00", "2026-03-02T10:00:00+08:00")
    # 北京时间 2026-02-01 00:30 属于 2 月，不会被并到 1 月。
    add(client, headers, "income", "50.00", "2026-02-01T00:30:00+08:00")

    body = months(client, headers)
    assert [item["month"] for item in body] == ["2026-03", "2026-02", "2026-01"]
    january = body[2]
    assert january["transaction_count"] == 3
    assert january["income"] == "3000.00"
    assert january["expense"] == "1500.00"
    assert january["balance"] == "1500.00"
    assert body[1]["balance"] == "50.00"
    assert body[0]["expense"] == "0.00"


def test_months_are_isolated_per_user(client: TestClient) -> None:
    first = register_and_login(client, "history_owner_a")
    second = register_and_login(client, "history_owner_b")
    add(client, first, "income", "100.00", "2026-05-10T12:00:00+08:00")
    assert [item["month"] for item in months(client, first)] == ["2026-05"]
    assert months(client, second) == []
