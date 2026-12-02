import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app

# The server checks a photo's first bytes, not the whole image, so a PNG header is enough.
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 64


@pytest.fixture
def settings(tmp_path) -> Settings:
    return Settings(data_dir=tmp_path / "data")


@pytest.fixture
def client(settings):
    with TestClient(create_app(settings)) as test_client:
        yield test_client


@pytest.fixture
def add(client):
    """Create a node through the API and return its JSON."""

    def _add(name: str, *, photo: bytes | None = None, **fields) -> dict:
        data = {"name": name, **{key: str(value) for key, value in fields.items()}}
        files = {"photo": ("photo.png", photo, "image/png")} if photo is not None else None
        response = client.post("/api/nodes", data=data, files=files)
        assert response.status_code == 201, response.text
        return response.json()

    return _add


@pytest.fixture
def home(add) -> dict:
    """Bedroom > Cupboard > Top shelf, a blue trunk in the cupboard, and two things."""
    bedroom = add("Bedroom", kind="place")
    cupboard = add("Cupboard", kind="place", parent_id=bedroom["id"])
    shelf = add("Top shelf", kind="place", parent_id=cupboard["id"])
    trunk = add(
        "Blue trunk", kind="container", parent_id=cupboard["id"], notes="winter clothes, blankets"
    )
    jacket = add("Winter jacket", parent_id=shelf["id"], tags="blue, warm", category="Clothes")
    shawl = add("Wool shawl", parent_id=trunk["id"], category="Clothes")
    return {
        "bedroom": bedroom,
        "cupboard": cupboard,
        "shelf": shelf,
        "trunk": trunk,
        "jacket": jacket,
        "shawl": shawl,
    }
