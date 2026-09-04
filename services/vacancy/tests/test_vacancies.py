from fastapi.testclient import TestClient
from app.main import app
from tests.tokens import auth

client = TestClient(app)
CANDIDATE, RECRUITER, ADMIN = auth(1, "candidate"), auth(2, "recruiter"), auth(3, "admin")
VACANCY = {"title": "Backend-разработчик", "company": "ООО Ромашка", "salary_min": 120000,
           "salary_max": 200000, "city": "Москва", "status": "active", "required_skills": ["Python", "PostgreSQL"]}


def create(payload=VACANCY, headers=RECRUITER):
    r = client.post("/api/vacancies/", json=payload, headers=headers)
    assert r.status_code == 201, r.text
    return r.json()["id"]


def test_create_search_and_visibility():
    create()
    create({**VACANCY, "status": "draft", "title": "Черновик"})
    assert client.post("/api/vacancies/", json=VACANCY, headers=CANDIDATE).status_code == 403
    r = client.get("/api/vacancies/?skills=python&city=Москва&salary_min=150000", headers=CANDIDATE)
    assert r.status_code == 200 and [v["title"] for v in r.json()] == ["Backend-разработчик"]
    assert len(client.get("/api/vacancies/?mine=true", headers=RECRUITER).json()) == 2
    assert len(client.get("/api/vacancies/", headers=ADMIN).json()) == 2


def test_apply_flow():
    vid = create()
    r = client.post(f"/api/vacancies/{vid}/apply", json={"resume_id": 10}, headers=CANDIDATE)
    assert r.status_code == 201 and r.json()["status"] == "new"
    assert client.post(f"/api/vacancies/{vid}/apply", json={"resume_id": 10}, headers=CANDIDATE).status_code == 409
    assert client.get(f"/api/vacancies/{vid}/applications", headers=CANDIDATE).status_code == 403
    apps = client.get(f"/api/vacancies/{vid}/applications", headers=RECRUITER).json()
    assert len(apps) == 1
    assert client.get(f"/api/vacancies/{vid}/applications", headers=auth(7, "recruiter")).status_code == 403
    r = client.put(f"/api/applications/{apps[0]['id']}/status", json={"status": "invited"}, headers=RECRUITER)
    assert r.status_code == 200 and r.json()["status"] == "invited"
    assert client.get("/api/applications/my", headers=CANDIDATE).json()[0]["status"] == "invited"


def test_apply_to_closed_vacancy():
    vid = create({**VACANCY, "status": "closed"})
    assert client.post(f"/api/vacancies/{vid}/apply", json={"resume_id": 1}, headers=CANDIDATE).status_code == 404


def test_update_and_delete():
    vid = create()
    r = client.put(f"/api/vacancies/{vid}", json={"status": "closed", "required_skills": ["go"]}, headers=RECRUITER)
    assert r.status_code == 200 and r.json()["status"] == "closed" and r.json()["required_skills"] == ["go"]
    assert client.put(f"/api/vacancies/{vid}", json={"title": "x"}, headers=auth(7, "recruiter")).status_code == 404
    assert client.delete(f"/api/vacancies/{vid}", headers=CANDIDATE).status_code == 404
    assert client.delete(f"/api/vacancies/{vid}", headers=ADMIN).status_code == 204


def test_unauthorized():
    assert client.get("/api/vacancies/").status_code in (401, 403)
