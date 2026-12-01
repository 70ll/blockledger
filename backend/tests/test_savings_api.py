"""储蓄接口：存入 / 取出为内部资金划转，余额由储蓄流水汇总得到。"""

from fastapi.testclient import TestClient

PREFIX = "/api/v1"
PASSWORD = "test_password_123"


def register_and_login(client: TestClient, username: str) -> dict[str, str]:
    registered = client.post(f"{PREFIX}/auth/register", json={"username": username, "password": PASSWORD})
    assert registered.status_code == 201, registered.text
    login = client.post(f"{PREFIX}/auth/login", json={"username": username, "password": PASSWORD})
    assert login.status_code == 200, login.text
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def savings(client: TestClient, headers: dict[str, str]) -> dict:
    response = client.get(f"{PREFIX}/savings", headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def test_savings_requires_authentication(client: TestClient) -> None:
    assert client.get(f"{PREFIX}/savings").status_code == 401


def test_empty_savings_returns_zero_balance(client: TestClient) -> None:
    headers = register_and_login(client, "savings_empty")
    body = savings(client, headers)
    assert body["balance"] == "0.00"
    assert body["total_deposited"] == "0.00"
    assert body["total_withdrawn"] == "0.00"
    assert body["goal"] is None
    assert body["entries"] == []


def test_deposit_and_withdraw_update_balance(client: TestClient) -> None:
    headers = register_and_login(client, "savings_flow")

    deposit = client.post(
        f"{PREFIX}/savings/deposits",
        headers=headers,
        json={"amount": "1200.00", "note": "工资结余"},
    )
    assert deposit.status_code == 201, deposit.text
    assert deposit.json()["balance"] == "1200.00"
    assert deposit.json()["entries"][0]["kind"] == "deposit"
    assert deposit.json()["entries"][0]["note"] == "工资结余"

    withdraw = client.post(
        f"{PREFIX}/savings/withdrawals",
        headers=headers,
        json={"amount": "200.50"},
    )
    assert withdraw.status_code == 201, withdraw.text
    body = withdraw.json()
    assert body["balance"] == "999.50"
    assert body["total_deposited"] == "1200.00"
    assert body["total_withdrawn"] == "200.50"
    assert [entry["kind"] for entry in body["entries"]] == ["withdraw", "deposit"]


def test_withdraw_more_than_balance_is_rejected(client: TestClient) -> None:
    headers = register_and_login(client, "savings_limit")
    client.post(f"{PREFIX}/savings/deposits", headers=headers, json={"amount": "100.00"})
    response = client.post(f"{PREFIX}/savings/withdrawals", headers=headers, json={"amount": "100.01"})
    assert response.status_code == 422
    assert savings(client, headers)["balance"] == "100.00"


def test_invalid_amounts_are_rejected(client: TestClient) -> None:
    headers = register_and_login(client, "savings_invalid")
    for payload in ({"amount": "0.00"}, {"amount": "-20.00"}, {"amount": "12.3"}, {"amount": "abc"}):
        response = client.post(f"{PREFIX}/savings/deposits", headers=headers, json=payload)
        assert response.status_code == 422, payload


def test_goal_can_be_saved_and_read(client: TestClient) -> None:
    headers = register_and_login(client, "savings_goal")
    response = client.put(
        f"{PREFIX}/savings/goal",
        headers=headers,
        json={"name": "新键盘", "target_amount": "5000.00"},
    )
    assert response.status_code == 200, response.text
    assert response.json()["goal"] == {"name": "新键盘", "target_amount": "5000.00"}

    client.post(f"{PREFIX}/savings/deposits", headers=headers, json={"amount": "3450.00"})
    body = savings(client, headers)
    assert body["goal"]["name"] == "新键盘"
    assert body["balance"] == "3450.00"


def test_savings_entries_are_isolated_per_user(client: TestClient) -> None:
    first = register_and_login(client, "savings_owner_a")
    second = register_and_login(client, "savings_owner_b")
    client.post(f"{PREFIX}/savings/deposits", headers=first, json={"amount": "500.00"})
    assert savings(client, first)["balance"] == "500.00"
    assert savings(client, second)["balance"] == "0.00"
