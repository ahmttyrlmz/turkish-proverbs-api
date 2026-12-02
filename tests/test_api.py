import json
import unicodedata

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models import Proverb
from app.repository import DATA_FILE, normalize

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_list_proverbs_returns_page():
    body = client.get("/proverbs").json()
    assert body["total"] == len(json.loads(DATA_FILE.read_text(encoding="utf-8")))
    assert len(body["items"]) == 20
    assert body["items"][0]["turkish"] == "Damlaya damlaya göl olur."


def test_pagination():
    total = len(json.loads(DATA_FILE.read_text(encoding="utf-8")))
    body = client.get("/proverbs", params={"limit": 5, "offset": total - 5}).json()
    assert [p["id"] for p in body["items"]] == list(range(total - 4, total + 1))


@pytest.mark.parametrize("limit", [0, 101])
def test_invalid_limit_is_rejected(limit):
    assert client.get("/proverbs", params={"limit": limit}).status_code == 422


def test_get_proverb_by_id():
    body = client.get("/proverbs/9").json()
    assert body["english_equivalent"] == "A friend in need is a friend indeed."


def test_unknown_proverb_returns_404():
    assert client.get("/proverbs/999").status_code == 404


@pytest.mark.parametrize(
    "query, expected_id",
    [
        ("sükût", 13),
        ("sukut", 13),  # works without a Turkish keyboard
        ("SÜKÛT", 13),
        ("once bitten", 11),  # English equivalent
        ("yoghurt blows", 11),  # literal translation, words in any order
    ],
)
def test_search(query, expected_id):
    ids = [p["id"] for p in client.get("/proverbs", params={"q": query}).json()["items"]]
    assert expected_id in ids


def test_search_with_no_results():
    body = client.get("/proverbs", params={"q": "spaceship"}).json()
    assert body == {"total": 0, "limit": 20, "offset": 0, "items": []}


def test_filter_by_tag():
    items = client.get("/proverbs", params={"tag": "friendship", "limit": 100}).json()["items"]
    assert items
    assert all("friendship" in p["tags"] for p in items)


def test_filter_by_missing_equivalent():
    items = client.get("/proverbs", params={"has_equivalent": False, "limit": 100}).json()["items"]
    assert items
    assert all(p["english_equivalent"] is None for p in items)


def test_random_proverb():
    body = client.get("/proverbs/random", params={"tag": "money"}).json()
    assert "money" in body["tags"]


def test_random_with_unknown_tag_returns_404():
    assert client.get("/proverbs/random", params={"tag": "unknown"}).status_code == 404


def test_tags():
    tags = {t["tag"]: t["count"] for t in client.get("/tags").json()}
    assert tags["friendship"] >= 3


def test_normalize():
    assert normalize("IŞIK Ağaç İstanbul") == "isik agac istanbul"
    assert normalize(unicodedata.normalize("NFD", "İŞİT sükût")) == "isit sukut"


def test_dataset_is_valid():
    """Every entry must validate, and ids must be unique and sequential."""
    raw = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    proverbs = [Proverb(**item) for item in raw]
    assert [p.id for p in proverbs] == list(range(1, len(proverbs) + 1))
    assert len({p.turkish for p in proverbs}) == len(proverbs)
    assert all(p.tags for p in proverbs)
