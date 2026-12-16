import os

os.environ.setdefault("JWT_SECRET_KEY", "chave-apenas-para-testes")

import pytest
from fastapi.testclient import TestClient

import backend.main as main
from backend.main import app
from backend.security import get_current_user


REQUESTER = {
    "user_id": 1,
    "full_name": "Camila Nogueira",
    "email": "camila.solicitante@example.com",
    "role": "Solicitante",
}

ANALYST = {
    "user_id": 3,
    "full_name": "Bruna Costa",
    "email": "bruna.n1@example.com",
    "role": "Analista N1",
}


class FakeCursor:
    def __init__(self, one_rows=None, all_rows=None, lastrowid=308):
        self.one_rows = list(one_rows or [])
        self.all_rows = list(all_rows or [])
        self.lastrowid = lastrowid
        self.calls = []

    def execute(self, query, parameters=None):
        self.calls.append((query, parameters))

    def fetchone(self):
        if self.one_rows:
            return self.one_rows.pop(0)
        return None

    def fetchall(self):
        return self.all_rows

    def close(self):
        pass


class FakeConnection:
    def __init__(self, cursor):
        self.fake_cursor = cursor
        self.committed = False
        self.rolled_back = False

    def cursor(self, dictionary=False):
        return self.fake_cursor

    def commit(self):
        self.committed = True

    def rollback(self):
        self.rolled_back = True

    def is_connected(self):
        return True

    def close(self):
        pass


@pytest.fixture
def client():
    app.dependency_overrides.clear()

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


def authenticate_as(user):
    app.dependency_overrides[get_current_user] = lambda: user


def patch_database(monkeypatch, cursor):
    connection = FakeConnection(cursor)
    monkeypatch.setattr(main, "get_connection", lambda: connection)
    return connection


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_login_success(client, monkeypatch):
    monkeypatch.setattr(
        main,
        "get_user_by_email",
        lambda email: {
            "user_id": 1,
            "password_hash": "hash-de-teste",
            "is_active": True,
        },
    )
    monkeypatch.setattr(main, "verify_password", lambda password, hashed: True)
    monkeypatch.setattr(
        main,
        "create_access_token",
        lambda user_id: "token-de-teste",
    )

    response = client.post(
        "/token",
        data={
            "username": "camila.solicitante@example.com",
            "password": "senha-de-teste",
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "access_token": "token-de-teste",
        "token_type": "bearer",
    }


def test_login_rejects_wrong_password(client, monkeypatch):
    monkeypatch.setattr(
        main,
        "get_user_by_email",
        lambda email: {
            "user_id": 1,
            "password_hash": "hash-de-teste",
            "is_active": True,
        },
    )
    monkeypatch.setattr(main, "verify_password", lambda password, hashed: False)

    response = client.post(
        "/token",
        data={
            "username": "camila.solicitante@example.com",
            "password": "senha-incorreta",
        },
    )

    assert response.status_code == 401


def test_protected_route_requires_login(client):
    response = client.get("/tickets")

    assert response.status_code == 401


def test_profile_returns_authenticated_user(client):
    authenticate_as(REQUESTER)

    response = client.get("/users/me")

    assert response.status_code == 200
    assert response.json()["full_name"] == "Camila Nogueira"
    assert response.json()["role_name"] == "Solicitante"


def test_requester_ticket_list_is_filtered_to_their_user(
    client,
    monkeypatch,
):
    authenticate_as(REQUESTER)

    cursor = FakeCursor(
        all_rows=[{"ticket_id": 10, "title": "Chamado da Camila"}]
    )
    patch_database(monkeypatch, cursor)

    response = client.get("/tickets")

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert "WHERE t.requester_id = %s" in cursor.calls[0][0]
    assert cursor.calls[0][1] == (REQUESTER["user_id"],)


@pytest.mark.parametrize(
    ("path", "payload"),
    [
        ("/tickets/10/status", {"status_id": 2}),
        ("/tickets/10/assignment", {"analyst_id": 3}),
    ],
)
def test_requester_cannot_manage_tickets(
    client,
    monkeypatch,
    path,
    payload,
):
    authenticate_as(REQUESTER)

    def database_must_not_be_called():
        pytest.fail("A rota tentou acessar o banco antes de negar a permissão.")

    monkeypatch.setattr(main, "get_connection", database_must_not_be_called)

    response = client.patch(path, json=payload)

    assert response.status_code == 403


def test_create_ticket_uses_logged_in_requester(client, monkeypatch):
    authenticate_as(REQUESTER)

    cursor = FakeCursor(lastrowid=308)
    connection = patch_database(monkeypatch, cursor)

    response = client.post(
        "/tickets",
        json={
            "title": "Teste automatizado",
            "description": "Chamado criado pelo teste da API.",
            "category_id": 2,
            "priority_id": 2,
        },
    )

    assert response.status_code == 201
    assert response.json()["ticket_id"] == 308
    assert cursor.calls[0][1] == (
        "Teste automatizado",
        "Chamado criado pelo teste da API.",
        REQUESTER["user_id"],
        2,
        2,
    )
    assert connection.committed


def test_analyst_updates_status_and_records_history(
    client,
    monkeypatch,
):
    authenticate_as(ANALYST)

    cursor = FakeCursor(
        one_rows=[
            {"status_name": "Aberto"},
            {"status_name": "Em atendimento"},
        ]
    )
    connection = patch_database(monkeypatch, cursor)

    response = client.patch(
        "/tickets/77/status",
        json={"status_id": 2},
    )

    assert response.status_code == 200
    assert response.json()["new_status"] == "Em atendimento"
    assert connection.committed

    history_call = next(
        call for call in cursor.calls
        if "INSERT INTO ticket_history" in call[0]
    )
    assert history_call[1] == (
        77,
        ANALYST["user_id"],
        "Aberto",
        "Em atendimento",
    )


def test_analyst_assigns_ticket_and_records_history(
    client,
    monkeypatch,
):
    authenticate_as(ANALYST)

    cursor = FakeCursor(
        one_rows=[
            {"assigned_to": None, "old_assignee": None},
            {"full_name": "Diego Almeida"},
        ]
    )
    connection = patch_database(monkeypatch, cursor)

    response = client.patch(
        "/tickets/77/assignment",
        json={"analyst_id": 4},
    )

    assert response.status_code == 200
    assert response.json()["assigned_to"] == "Diego Almeida"
    assert connection.committed

    history_call = next(
        call for call in cursor.calls
        if "INSERT INTO ticket_history" in call[0]
    )
    assert history_call[1] == (
        77,
        ANALYST["user_id"],
        "Não atribuído",
        "Diego Almeida",
    )