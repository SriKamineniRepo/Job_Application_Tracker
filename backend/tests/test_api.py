import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

engine = create_engine(
    "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
)
TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)


@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    def override():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override
    yield TestClient(app)
    app.dependency_overrides.clear()


def make(client, **overrides):
    payload = {"company": "Acme", "role": "Senior .NET Developer", "status": "Applied"}
    payload.update(overrides)
    return client.post("/api/applications", json=payload)


def test_create_and_read(client):
    res = make(client, location="Austin, TX", applied_date="2026-12-08")
    assert res.status_code == 201
    body = res.json()
    assert body["id"] == 1 and body["company"] == "Acme"

    got = client.get(f"/api/applications/{body['id']}")
    assert got.status_code == 200 and got.json()["location"] == "Austin, TX"


def test_list_filter_and_search(client):
    make(client, company="Acme", status="Applied")
    make(client, company="Globex", role="Backend Engineer", status="Interview")
    make(client, company="Initech", status="Interview")

    assert len(client.get("/api/applications").json()) == 3
    interviews = client.get("/api/applications", params={"status": "Interview"}).json()
    assert {a["company"] for a in interviews} == {"Globex", "Initech"}
    found = client.get("/api/applications", params={"q": "backend"}).json()
    assert [a["company"] for a in found] == ["Globex"]


def test_put_replaces_all_fields(client):
    app_id = make(client, notes="first call booked").json()["id"]
    res = client.put(
        f"/api/applications/{app_id}",
        json={"company": "Acme Corp", "role": "Lead Engineer", "status": "Offer"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["company"] == "Acme Corp" and body["status"] == "Offer"
    assert body["notes"] is None  # PUT replaces the whole record


def test_patch_updates_only_sent_fields(client):
    app_id = make(client, notes="keep me").json()["id"]
    res = client.patch(f"/api/applications/{app_id}", json={"status": "Rejected"})
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "Rejected" and body["notes"] == "keep me"


def test_delete(client):
    app_id = make(client).json()["id"]
    assert client.delete(f"/api/applications/{app_id}").status_code == 204
    assert client.get(f"/api/applications/{app_id}").status_code == 404


def test_not_found(client):
    assert client.get("/api/applications/999").status_code == 404
    assert client.put("/api/applications/999", json={"company": "x", "role": "y"}).status_code == 404
    assert client.patch("/api/applications/999", json={"status": "Offer"}).status_code == 404
    assert client.delete("/api/applications/999").status_code == 404


@pytest.mark.parametrize(
    "payload",
    [
        {"company": "", "role": "Dev"},
        {"company": "Acme"},
        {"company": "Acme", "role": "Dev", "status": "Maybe"},
        {"company": "Acme", "role": "Dev", "applied_date": "not-a-date"},
    ],
)
def test_validation_errors(client, payload):
    assert client.post("/api/applications", json=payload).status_code == 422


def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}
