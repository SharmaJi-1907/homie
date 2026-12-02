def names(response) -> list[str]:
    assert response.status_code == 200, response.text
    return [node["name"] for node in response.json()]


def test_question_words_are_ignored_in_english_and_hinglish(client, home):
    assert names(client.get("/api/nodes", params={"q": "where is my blue jacket?"})) == [
        "Winter jacket"
    ]
    assert names(client.get("/api/nodes", params={"q": "mera blue jacket kaha hai"})) == [
        "Winter jacket"
    ]


def test_devanagari_question_words_are_ignored(client, add):
    add("चावल", category="Groceries")
    assert names(client.get("/api/nodes", params={"q": "मेरा चावल कहाँ है?"})) == ["चावल"]


def test_plural_finds_singular(client, home):
    assert "Winter jacket" in names(client.get("/api/nodes", params={"q": "jackets"}))


def test_a_place_name_finds_the_place_and_everything_inside(client, home):
    found = set(names(client.get("/api/nodes", params={"q": "cupboard"})))
    assert found == {"Cupboard", "Top shelf", "Blue trunk", "Winter jacket", "Wool shawl"}


def test_a_box_is_found_by_what_it_holds(client, home):
    assert "Blue trunk" in names(client.get("/api/nodes", params={"q": "blankets"}))


def test_every_word_must_match(client, home):
    assert names(client.get("/api/nodes", params={"q": "wool trunk"})) == ["Wool shawl"]


def test_wildcards_are_treated_as_plain_characters(client, home):
    assert names(client.get("/api/nodes", params={"q": "%"})) == []
    assert names(client.get("/api/nodes", params={"q": "_"})) == []


def test_empty_query_lists_everything_most_recent_first(client, home):
    assert names(client.get("/api/nodes"))[0] == "Wool shawl"


def test_kind_filter_and_path_sort(client, home):
    response = client.get(
        "/api/nodes", params=[("kind", "place"), ("kind", "container"), ("sort", "path")]
    )
    assert [node["path"] for node in response.json()] == [
        "Bedroom",
        "Bedroom > Cupboard",
        "Bedroom > Cupboard > Blue trunk",
        "Bedroom > Cupboard > Top shelf",
    ]


def test_unknown_kind_or_sort_is_rejected(client):
    assert client.get("/api/nodes", params={"kind": "room"}).status_code == 422
    assert client.get("/api/nodes", params={"sort": "name"}).status_code == 422


def test_inside_finds_nested_things_but_not_the_node_itself(client, home):
    found = set(names(client.get("/api/nodes", params={"inside": home["cupboard"]["id"]})))
    assert found == {"Top shelf", "Blue trunk", "Winter jacket", "Wool shawl"}


def test_inside_an_unknown_node_is_404(client):
    assert client.get("/api/nodes", params={"inside": 999}).status_code == 404


def test_category_filter_ignores_case(client, home):
    found = names(client.get("/api/nodes", params={"category": "clothes"}))
    assert set(found) == {"Winter jacket", "Wool shawl"}


def test_results_carry_location_and_last_seen(client, home):
    jacket = client.get("/api/nodes", params={"q": "jacket"}).json()[0]
    assert jacket["location"] == "Bedroom > Cupboard > Top shelf"
    assert jacket["last_seen"].endswith("Z")
