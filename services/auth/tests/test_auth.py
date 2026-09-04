from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

CANDIDATE = {
    "email": "ivanov@example.com",
    "password": "securepassword",
    "first_name": "Иван",
    "last_name": "Иванов",
    "role": "candidate",
}


def login(email, password):
    r = client.post("/api/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_register_user():
    response = client.post("/api/auth/register", json=CANDIDATE)
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "ivanov@example.com"
    assert "password_hash" not in data


def test_register_admin_forbidden():
    r = client.post("/api/auth/register", json={**CANDIDATE, "role": "admin"})
    assert r.status_code == 403


def test_login_and_me():
    client.post("/api/auth/register", json=CANDIDATE)
    headers = login(CANDIDATE["email"], CANDIDATE["password"])
    r = client.get("/api/auth/me", headers=headers)
    assert r.status_code == 200 and r.json()["role"] == "candidate"
    assert client.get("/api/auth/me").status_code in (401, 403)


def test_admin_blocks_user():
    uid = client.post("/api/auth/register", json=CANDIDATE).json()["id"]
    admin = login("admin@example.com", "admin-pass")
    assert client.get("/api/auth/users", headers=admin).status_code == 200
    r = client.put(f"/api/auth/users/{uid}/block", headers=admin)
    assert r.status_code == 200 and r.json()["is_active"] is False
    r = client.post("/api/auth/login", json={"email": CANDIDATE["email"], "password": CANDIDATE["password"]})
    assert r.status_code == 401
    candidate_headers = None
    r = client.get("/api/auth/users", headers=login("admin@example.com", "admin-pass"))
    assert r.status_code == 200


def test_candidate_cannot_list_users():
    client.post("/api/auth/register", json=CANDIDATE)
    headers = login(CANDIDATE["email"], CANDIDATE["password"])
    assert client.get("/api/auth/users", headers=headers).status_code == 403
