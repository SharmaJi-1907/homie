from tests.conftest import PNG

# --- adding ---------------------------------------------------------------------


def test_adding_a_thing_with_a_photo_stores_and_serves_it(client, add, settings):
    node = add("Passport", photo=PNG, category="Documents", tags="Travel, travel , ID")
    assert node["kind"] == "item"
    assert node["tags"] == ["travel", "id"]
    assert node["photo_url"].endswith(".png")
    assert client.get(node["photo_url"]).content == PNG
    assert len(list(settings.photo_dir.glob("*.png"))) == 1
    assert not list(settings.photo_dir.glob(".*.part"))


def test_adding_without_choosing_a_photo_works(client):
    # Browsers send an empty file field when no photo was chosen.
    response = client.post(
        "/api/nodes",
        data={"name": "Charger"},
        files={"photo": ("", b"", "application/octet-stream")},
    )
    assert response.status_code == 201, response.text
    assert response.json()["photo_url"] is None


def test_new_node_has_a_created_history_entry(add, home):
    detail = home["jacket"]
    assert detail["history"][0]["event"] == "created"
    assert detail["history"][0]["location"] == "Bedroom > Cupboard > Top shelf"
    assert detail["last_seen"] == detail["history"][0]["timestamp"]


def test_location_and_path_follow_the_tree(home):
    shawl = home["shawl"]
    assert shawl["location"] == "Bedroom > Cupboard > Blue trunk"
    assert shawl["path"] == "Bedroom > Cupboard > Blue trunk > Wool shawl"
    assert home["bedroom"]["location"] == ""


def test_blank_name_is_rejected(client):
    response = client.post("/api/nodes", data={"name": "   "})
    assert response.status_code == 422
    assert response.json()["detail"] == "The name cannot be blank."


def test_unknown_kind_is_rejected(client):
    assert client.post("/api/nodes", data={"name": "Shelf", "kind": "room"}).status_code == 422


def test_negative_quantity_and_bad_date_are_rejected(client):
    assert client.post("/api/nodes", data={"name": "Rice", "qty": "-1"}).status_code == 422
    assert client.post("/api/nodes", data={"name": "Rice", "expiry": "31/12"}).status_code == 422


def test_missing_parent_is_rejected(client):
    response = client.post("/api/nodes", data={"name": "Socks", "parent_id": "999"})
    assert response.status_code == 404


def test_things_cannot_be_put_inside_an_item(client, home):
    response = client.post(
        "/api/nodes", data={"name": "Gloves", "parent_id": str(home["jacket"]["id"])}
    )
    assert response.status_code == 409


def test_non_image_photo_is_rejected_and_nothing_is_saved(client, settings):
    response = client.post(
        "/api/nodes",
        data={"name": "Fake"},
        files={"photo": ("photo.jpg", b"<html>not an image</html>", "image/jpeg")},
    )
    assert response.status_code == 415
    assert client.get("/api/nodes").json() == []
    assert not any(settings.photo_dir.iterdir())


def test_photo_over_the_size_limit_is_rejected(tmp_path):
    from fastapi.testclient import TestClient

    from app.config import Settings
    from app.main import create_app

    settings = Settings(data_dir=tmp_path / "data", max_photo_bytes=10)
    with TestClient(create_app(settings)) as client:
        response = client.post(
            "/api/nodes", data={"name": "Big"}, files={"photo": ("p.png", PNG, "image/png")}
        )
    assert response.status_code == 413


def test_photo_is_not_kept_when_the_parent_is_invalid(client, settings):
    response = client.post(
        "/api/nodes",
        data={"name": "Lost", "parent_id": "999"},
        files={"photo": ("p.png", PNG, "image/png")},
    )
    assert response.status_code == 404
    assert not any(settings.photo_dir.iterdir())


# --- reading --------------------------------------------------------------------


def test_child_count(client, home):
    cupboard = client.get(f"/api/nodes/{home['cupboard']['id']}").json()
    assert cupboard["child_count"] == 2


def test_unknown_node_is_404(client):
    assert client.get("/api/nodes/999").status_code == 404


# --- moving ---------------------------------------------------------------------


def test_moving_adds_a_history_entry_newest_first(client, home):
    jacket, trunk = home["jacket"], home["trunk"]
    response = client.patch(f"/api/nodes/{jacket['id']}", json={"parent_id": trunk["id"]})
    assert response.status_code == 200
    moved = response.json()
    assert moved["location"] == "Bedroom > Cupboard > Blue trunk"
    assert [h["event"] for h in moved["history"]] == ["moved", "created"]
    assert moved["history"][1]["location"] == "Bedroom > Cupboard > Top shelf"
    assert moved["last_seen"] == moved["history"][0]["timestamp"]


def test_moving_a_box_moves_what_is_inside(client, add, home):
    hall = add("Hall", kind="place")
    client.patch(f"/api/nodes/{home['trunk']['id']}", json={"parent_id": hall["id"]})
    shawl = client.get(f"/api/nodes/{home['shawl']['id']}").json()
    assert shawl["location"] == "Hall > Blue trunk"
    # The shawl itself was not handled, so its own history is unchanged.
    assert [h["event"] for h in shawl["history"]] == ["created"]


def test_a_box_cannot_go_inside_itself_or_what_it_holds(client, add, home):
    trunk = home["trunk"]
    bag = add("Small bag", kind="container", parent_id=trunk["id"])
    url = f"/api/nodes/{trunk['id']}"
    assert client.patch(url, json={"parent_id": trunk["id"]}).status_code == 409
    assert client.patch(url, json={"parent_id": bag["id"]}).status_code == 409


def test_moving_into_an_item_is_refused(client, home):
    url = f"/api/nodes/{home['shawl']['id']}"
    assert client.patch(url, json={"parent_id": home["jacket"]["id"]}).status_code == 409


def test_moving_to_nowhere_is_allowed(client, home):
    response = client.patch(f"/api/nodes/{home['jacket']['id']}", json={"parent_id": None})
    assert response.status_code == 200
    assert response.json()["location"] == ""


def test_editing_without_moving_adds_no_history(client, home):
    url = f"/api/nodes/{home['jacket']['id']}"
    response = client.patch(url, json={"name": "Blue jacket", "tags": ["Blue", "blue", "Wool"]})
    body = response.json()
    assert body["name"] == "Blue jacket"
    assert body["tags"] == ["blue", "wool"]
    assert len(body["history"]) == 1


def test_a_box_holding_things_cannot_become_an_item(client, home):
    url = f"/api/nodes/{home['trunk']['id']}"
    assert client.patch(url, json={"kind": "item"}).status_code == 409


def test_patch_rejects_unknown_fields_and_empty_required_ones(client, home):
    url = f"/api/nodes/{home['jacket']['id']}"
    assert client.patch(url, json={"place_id": 1}).status_code == 422
    assert client.patch(url, json={"name": None}).status_code == 422
    assert client.patch(url, json={"name": "  "}).status_code == 422
    assert client.patch(url, json={"qty": -2}).status_code == 422


# --- deleting -------------------------------------------------------------------


def test_a_place_holding_things_cannot_be_deleted(client, home):
    assert client.delete(f"/api/nodes/{home['shelf']['id']}").status_code == 409


def test_deleting_a_thing_removes_it_its_history_and_its_photo(client, add, settings, home):
    passport = add("Passport", photo=PNG, parent_id=home["shelf"]["id"])
    assert client.delete(f"/api/nodes/{passport['id']}").status_code == 204
    assert client.get(f"/api/nodes/{passport['id']}").status_code == 404
    assert not any(settings.photo_dir.iterdir())


def test_history_keeps_the_old_location_after_that_place_is_deleted(client, add, home):
    jacket, shelf = home["jacket"], home["shelf"]
    hall = add("Hall", kind="place")
    client.patch(f"/api/nodes/{jacket['id']}", json={"parent_id": hall["id"]})
    assert client.delete(f"/api/nodes/{shelf['id']}").status_code == 204
    history = client.get(f"/api/nodes/{jacket['id']}").json()["history"]
    assert history[1]["location"] == "Bedroom > Cupboard > Top shelf"
    assert history[1]["parent_id"] is None
