from fastapi.testclient import TestClient
from app.main import app
from tests.tokens import auth

client = TestClient(app)
CANDIDATE, RECRUITER = auth(1, "candidate"), auth(2, "recruiter")
RESUME = {"title": "Python-разработчик", "summary": "Backend", "experience_years": 3,
          "salary_expectation": 150000, "city": "Москва", "skills": ["Python", "PostgreSQL"]}


def test_create_and_get():
    r = client.post("/api/resumes/", json=RESUME, headers=CANDIDATE)
    assert r.status_code == 201
    rid = r.json()["id"]
    assert sorted(r.json()["skills"]) == ["postgresql", "python"]
    assert client.get(f"/api/resumes/{rid}", headers=CANDIDATE).status_code == 200
    assert client.get(f"/api/resumes/{rid}", headers=auth(9, "candidate")).status_code == 403


def test_recruiter_cannot_create():
    assert client.post("/api/resumes/", json=RESUME, headers=RECRUITER).status_code == 403


def test_search_filters():
    client.post("/api/resumes/", json=RESUME, headers=CANDIDATE)
    client.post("/api/resumes/", json={**RESUME, "city": "Казань", "skills": ["java"]}, headers=CANDIDATE)
    assert client.get("/api/resumes/", headers=CANDIDATE).status_code == 403
    r = client.get("/api/resumes/?skills=python&city=Москва&min_experience=2", headers=RECRUITER)
    assert r.status_code == 200 and len(r.json()) == 1
    assert len(client.get("/api/resumes/?skills=Python,Java", headers=RECRUITER).json()) == 2
    assert len(client.get("/api/resumes/?salary_max=100000", headers=RECRUITER).json()) == 0


def test_update_and_delete():
    rid = client.post("/api/resumes/", json=RESUME, headers=CANDIDATE).json()["id"]
    r = client.put(f"/api/resumes/{rid}", json={"skills": ["go"], "city": "Тверь"}, headers=CANDIDATE)
    assert r.status_code == 200 and r.json()["skills"] == ["go"] and r.json()["city"] == "Тверь"
    assert client.delete(f"/api/resumes/{rid}", headers=RECRUITER).status_code == 403
    assert client.delete(f"/api/resumes/{rid}", headers=auth(3, "admin")).status_code == 204
    assert client.get(f"/api/resumes/{rid}", headers=CANDIDATE).status_code == 404
