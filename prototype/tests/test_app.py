from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_web_app_is_served_at_the_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "<title>Homie</title>" in response.text


def test_building_the_app_touches_no_files(tmp_path):
    data_dir = tmp_path / "data"
    create_app(Settings(data_dir=data_dir))
    assert not data_dir.exists()


def test_starting_the_app_creates_the_data_folder(tmp_path):
    settings = Settings(data_dir=tmp_path / "data")
    with TestClient(create_app(settings)):
        assert settings.db_path.exists()
        assert settings.photo_dir.is_dir()


def test_api_docs_are_off_by_default(client):
    # FastAPI's docs page loads scripts from a public CDN, which would break the privacy promise.
    assert client.get("/docs").status_code == 404
    assert client.get("/openapi.json").status_code == 200


def test_api_docs_can_be_switched_on(tmp_path):
    settings = Settings(data_dir=tmp_path / "data", api_docs=True)
    with TestClient(create_app(settings)) as client:
        assert client.get("/docs").status_code == 200
