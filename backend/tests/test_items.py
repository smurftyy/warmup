from typing import Any
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import ListShare

NOT_FOUND = {"detail": "This item could not be found."}


def create_list(client: TestClient, name: str = "Groceries") -> str:
    return str(client.post("/api/lists", json={"name": name}).json()["id"])


def add(client: TestClient, list_id: str, text: str = "Milk", **fields: Any) -> dict[str, Any]:
    response = client.post(f"/api/lists/{list_id}/items", json={"text": text, **fields})
    assert response.status_code == 201
    item: dict[str, Any] = response.json()
    return item


def saved_items(client: TestClient, list_id: str) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = client.get(f"/api/lists/{list_id}").json()["items"]
    return items


# Endpoints


def test_add_returns_the_item_and_saves_it(ada: TestClient) -> None:
    list_id = create_list(ada)
    item = add(ada, list_id, "  Milk  ")
    assert item == {
        "id": item["id"],
        "list_id": list_id,
        "text": "Milk",
        "is_done": False,
        "due_date": None,
        "position": 0,
    }
    assert saved_items(ada, list_id) == [item]


def test_new_items_go_to_the_bottom_of_their_own_list(ada: TestClient) -> None:
    first, second = create_list(ada), create_list(ada, "Work")
    items = [add(ada, first, text) for text in ("a", "b", "c")]
    assert [item["position"] for item in items] == [0, 1, 2]
    assert add(ada, second)["position"] == 0

    ada.delete(f"/api/items/{items[1]['id']}")
    assert add(ada, first, "d")["position"] == 3
    assert [item["text"] for item in saved_items(ada, first)] == ["a", "c", "d"]


def test_edit_changes_only_the_fields_sent(ada: TestClient) -> None:
    list_id = create_list(ada)
    item = add(ada, list_id, due_date="2027-01-05")
    url = f"/api/items/{item['id']}"

    for change in (
        {"text": "Oat milk"},
        {"is_done": True},
        {"due_date": "2027-02-28"},
        {"is_done": False, "text": "Soy milk"},
        {"due_date": None},
        {},
    ):
        response = ada.patch(url, json=change)
        item = {**item, **change}
        assert (response.status_code, response.json()) == (200, item)
        assert saved_items(ada, list_id) == [item]


def test_open_count_follows_done_and_deleted_items(ada: TestClient) -> None:
    list_id = create_list(ada)
    milk, bread = add(ada, list_id), add(ada, list_id, "Bread")

    def open_count() -> int:
        return int(ada.get("/api/lists").json()[0]["open_count"])

    assert open_count() == 2
    ada.patch(f"/api/items/{milk['id']}", json={"is_done": True})
    assert open_count() == 1
    ada.patch(f"/api/items/{milk['id']}", json={"is_done": False})
    assert open_count() == 2
    ada.delete(f"/api/items/{bread['id']}")
    assert open_count() == 1


def test_delete_removes_only_that_item(ada: TestClient) -> None:
    list_id = create_list(ada)
    doomed, kept = add(ada, list_id), add(ada, list_id, "Bread")
    assert ada.delete(f"/api/items/{doomed['id']}").status_code == 204
    assert saved_items(ada, list_id) == [kept]
    assert ada.delete(f"/api/items/{doomed['id']}").status_code == 404


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("text", "", "Enter some text for the item."),
        ("text", "   ", "Enter some text for the item."),
        ("text", "x" * 501, "Use 500 characters or fewer."),
        ("text", "a\0b", "This contains a character that cannot be used."),
        ("due_date", "", "Enter a valid date."),
        ("due_date", "2027-02-30", "Enter a valid date."),
        ("due_date", "2027-01-05T10:00:00", "Enter a valid date."),
        ("due_date", 1, "Enter a valid date."),
    ],
)
def test_invalid_fields_are_a_422(ada: TestClient, field: str, value: object, message: str) -> None:
    list_id = create_list(ada)
    item = add(ada, list_id)
    for response in (
        ada.post(f"/api/lists/{list_id}/items", json={"text": "Bread", field: value}),
        ada.patch(f"/api/items/{item['id']}", json={field: value}),
    ):
        assert response.status_code == 422
        [error] = response.json()["detail"]
        assert (error["loc"], error["msg"]) == (["body", field], message)
    assert saved_items(ada, list_id) == [item]


@pytest.mark.parametrize("change", [{"text": None}, {"is_done": None}, {"is_done": "yes"}])
def test_text_and_done_cannot_be_removed(ada: TestClient, change: dict[str, object]) -> None:
    list_id = create_list(ada)
    item = add(ada, list_id)
    assert ada.patch(f"/api/items/{item['id']}", json=change).status_code == 422
    assert saved_items(ada, list_id) == [item]


def test_longest_text_counts_characters_not_bytes(ada: TestClient) -> None:
    assert add(ada, create_list(ada), f" {'🥛' * 500} ")["text"] == "🥛" * 500


# Access


def test_someone_elses_items_look_like_missing_ones(ada: TestClient, bob: TestClient) -> None:
    list_id = create_list(ada)
    item = add(ada, list_id)
    create_list(bob)

    for target in (item["id"], str(uuid4()), "not-an-id"):
        for response in (
            bob.patch(f"/api/items/{target}", json={"text": "Mine now"}),
            bob.delete(f"/api/items/{target}"),
        ):
            assert (response.status_code, response.json()) == (404, NOT_FOUND)
    assert bob.post(f"/api/lists/{list_id}/items", json={"text": "Planted"}).status_code == 404
    assert saved_items(ada, list_id) == [item]


def test_an_item_cannot_be_moved_to_another_list(ada: TestClient, bob: TestClient) -> None:
    adas, bobs = create_list(ada), create_list(bob)
    planted = {"text": "Milk", "list_id": adas, "position": 99}
    item = bob.post(f"/api/lists/{bobs}/items", json=planted).json()
    assert (item["list_id"], item["position"]) == (bobs, 0)

    response = bob.patch(f"/api/items/{item['id']}", json={"list_id": adas, "position": 99})
    assert response.json() == item
    assert saved_items(ada, adas) == []


def test_every_endpoint_needs_a_login(client: TestClient) -> None:
    body = {"text": "Milk"}
    assert client.post(f"/api/lists/{uuid4()}/items", json=body).status_code == 401
    assert client.patch(f"/api/items/{uuid4()}", json=body).status_code == 401
    assert client.delete(f"/api/items/{uuid4()}").status_code == 401


def test_a_collaborator_can_add_edit_and_delete_items(
    ada: TestClient, bob: TestClient, db: Session
) -> None:
    list_id = create_list(ada)
    bob_id = UUID(bob.get("/api/auth/me").json()["id"])
    db.add(ListShare(list_id=UUID(list_id), user_id=bob_id))
    db.flush()

    item = add(bob, list_id)
    url = f"/api/items/{item['id']}"
    assert bob.patch(url, json={"is_done": True}).status_code == 200
    assert saved_items(ada, list_id) == [{**item, "is_done": True}]
    assert bob.delete(url).status_code == 204
