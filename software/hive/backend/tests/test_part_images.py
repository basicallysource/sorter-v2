"""Pictures of parts: the bulk write, the reads, and who may do each.

The catalog is a REAL ProfileCatalogService over a temp parts.db, as in
test_public_catalog.py, so BrickLink numbers resolve the way they do in
production.
"""

from __future__ import annotations

import pytest

from app.config import settings
from app.services import profile_catalog as pc
from app.services.profile_engine import db as profile_db

CATEGORIES = [{"id": 11, "name": "Bricks"}, {"id": 14, "name": "Plates"}, {"id": 21, "name": "Plates Round"}]
PARTS = [
    {"part_num": "3001", "name": "Brick 2 x 4", "part_cat_id": 11, "external_ids": {"BrickLink": ["3001"]}},
    {"part_num": "3003", "name": "Brick 2 x 2", "part_cat_id": 11, "external_ids": {"BrickLink": ["3003"]}},
    {"part_num": "3004", "name": "Brick 1 x 2", "part_cat_id": 11, "external_ids": {"BrickLink": ["3004"]}},
    {"part_num": "3020", "name": "Plate 2 x 4", "part_cat_id": 14, "external_ids": {"BrickLink": ["3020"]}},
    # The catalog's number for what BrickLink calls 4073.
    {"part_num": "6141", "name": "Plate Round 1 x 1 with Solid Stud", "part_cat_id": 21,
     "external_ids": {"BrickLink": ["4073"]}},
]
COLORS = [
    {"id": 4, "name": "Red", "rgb": "C91A09", "is_trans": False,
     "external_ids": {"BrickLink": {"ext_ids": [5], "ext_descrs": [["Red"]]}}},
    {"id": 71, "name": "Light Bluish Gray", "rgb": "A0A5A9", "is_trans": False,
     "external_ids": {"BrickLink": {"ext_ids": [86], "ext_descrs": [["Light Bluish Gray"]]}}},
]

A, B = "series-a", "series-b"


def _picture(part_num, color_id, variant=A, view="front", theme="light", **extra):
    out = {
        "part_num": part_num,
        "color_id": color_id,
        "variant": variant,
        "view": view,
        "azimuth_deg": -28.0,
        "elevation_deg": 30.0,
        "theme": theme,
        "url": f"https://pictures.example.com/{variant}/{part_num}-{color_id}-{view}-{theme}.png",
        "width": 192,
        "height": 144,
    }
    out.update(extra)
    return out


PICTURES = [
    _picture("3001", 5),
    _picture("3001", 5, theme="dark"),
    _picture("3003", 86),
    _picture("4073", 86),
    _picture("3020", 86, variant=B),
    _picture("3004", None, view=None, theme=None),
]


def _bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def catalog(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "SORTING_PROFILE_PARTS_DB_PATH", str(tmp_path / "parts.db"))
    monkeypatch.setattr(pc, "_catalog_service", None)
    svc = pc.get_profile_catalog_service()
    conn = svc._conn
    profile_db.upsertCategories(conn, CATEGORIES)
    profile_db.upsertColors(conn, COLORS)
    profile_db.upsertParts(conn, PARTS)
    conn.commit()
    profile_db.reloadPartsData(conn, svc._parts_data)
    yield svc


def _admin_login(client, db):
    from app.models.user import User
    from tests.conftest import _auth_headers, _login_user, _register_user

    _register_user(client, "images-admin@test.com", "Password123!", "Images Admin")
    _login_user(client, "images-admin@test.com", "Password123!")
    user = db.query(User).filter(User.email == "images-admin@test.com").first()
    user.role = "admin"
    db.commit()
    _login_user(client, "images-admin@test.com", "Password123!")
    return _auth_headers(client)


def _mint(client, headers, scopes):
    r = client.post("/api/auth/api-keys", json={"name": "images-key", "scopes": scopes}, headers=headers)
    assert r.status_code == 200, r.text
    return r.json()["raw_token"]


@pytest.fixture
def keys(client, db, catalog):
    headers = _admin_login(client, db)
    return {
        "read": _mint(client, headers, ["images:read"]),
        "write": _mint(client, headers, ["images:write"]),
        "parts": _mint(client, headers, ["parts:read"]),
        "both": _mint(client, headers, ["parts:read", "images:read"]),
    }


def _write(client, keys, pictures=PICTURES, **params):
    r = client.post("/api/admin/part-images", json={"images": pictures}, params=params, headers=_bearer(keys["write"]))
    assert r.status_code == 200, r.text
    return r.json()


def _get(client, keys, path, key="read", **params):
    r = client.get(path, params=params, headers=_bearer(keys[key]))
    assert r.status_code == 200, r.text
    return r.json()


class TestAuth:
    def test_reads_need_a_key_with_images_read(self, client, keys):
        assert client.get("/api/public/part-images").status_code == 401
        r = client.get("/api/public/part-images", headers=_bearer(keys["parts"]))
        assert r.status_code == 403
        assert "images:read" in r.json()["error"]
        assert client.get("/api/public/part-images", headers=_bearer(keys["read"])).status_code == 200

    def test_writing_needs_images_write(self, client, keys):
        r = client.post("/api/admin/part-images", json={"images": PICTURES}, headers=_bearer(keys["read"]))
        assert r.status_code == 403

    def test_a_member_cannot_write(self, client, db, catalog):
        from tests.conftest import _auth_headers, _login_user, _register_user

        _register_user(client, "images-member@test.com", "Password123!", "Member")
        _login_user(client, "images-member@test.com", "Password123!")
        r = client.post("/api/admin/part-images", json={"images": PICTURES}, headers=_auth_headers(client))
        assert r.status_code == 403


class TestWrite:
    def test_creates_then_changes_nothing_the_second_time(self, client, keys):
        first = _write(client, keys)
        assert (first["created"], first["updated"], first["unchanged"], first["skipped"]) == (6, 0, 0, 0)
        second = _write(client, keys)
        assert (second["created"], second["updated"], second["unchanged"], second["skipped"]) == (0, 0, 6, 0)

    def test_a_changed_url_updates_in_place(self, client, keys):
        _write(client, keys)
        moved = _picture("3001", 5, url="https://pictures.example.com/moved.png")
        result = _write(client, keys, [moved])
        assert (result["created"], result["updated"]) == (0, 1)
        body = _get(client, keys, "/api/public/parts/3001/images", theme="light")
        assert [i["url"] for i in body["images"]] == ["https://pictures.example.com/moved.png"]

    def test_dry_run_keeps_nothing(self, client, keys):
        assert _write(client, keys, dry_run="true")["created"] == 6
        assert _get(client, keys, "/api/public/part-images")["total"] == 0

    def test_bricklink_numbers_resolve_and_unknown_parts_are_named(self, client, keys):
        result = _write(client, keys, [_picture("4073", 86), _picture("99999x", 86)])
        assert result["created"] == 2
        assert result["unknown_parts"] == ["99999x"]
        body = _get(client, keys, "/api/public/part-images", part_num="6141")
        image = body["images"][0]
        assert (image["part_num"], image["bricklink_item_no"], image["color_name"]) == (
            "6141", "4073", "Light Bluish Gray"
        )

    def test_the_same_picture_twice_in_one_write_is_skipped(self, client, keys):
        result = _write(client, keys, [_picture("3001", 5), _picture("3001", 5)])
        assert (result["created"], result["skipped"]) == (1, 1)

    def test_before_any_write_every_read_is_empty(self, client, keys):
        assert _get(client, keys, "/api/public/parts/3001", key="both")["images"] == []
        assert _get(client, keys, "/api/public/parts/3001/images")["images"] == []
        assert _get(client, keys, "/api/public/categories/11/images")["parts"] == []
        assert _get(client, keys, "/api/public/part-images/variants")["variants"] == []

    def test_colors_without_an_id_are_told_apart_by_label(self, client, keys):
        first, second = (_picture("3001", None, color_label=label) for label in ("sea-green", "sky"))
        assert _write(client, keys, [first, second])["created"] == 2
        assert _write(client, keys, [first, second])["unchanged"] == 2
        labeled = _get(client, keys, "/api/public/part-images", color_label="sky")["images"]
        assert [(i["color_id"], i["color_label"]) for i in labeled] == [(None, "sky")]

    def test_a_bad_picture_is_refused(self, client, keys):
        r = client.post(
            "/api/admin/part-images",
            json={"images": [_picture("3001", 5, theme="sepia")]},
            headers=_bearer(keys["write"]),
        )
        assert r.status_code == 422


class TestReads:
    @pytest.fixture(autouse=True)
    def _written(self, client, keys):
        _write(client, keys)

    def test_list_filters(self, client, keys):
        assert _get(client, keys, "/api/public/part-images")["total"] == 6
        assert _get(client, keys, "/api/public/part-images", variant=B)["total"] == 1
        assert _get(client, keys, "/api/public/part-images", theme="dark")["total"] == 1
        assert _get(client, keys, "/api/public/part-images", color_id=86)["total"] == 3
        bricks = _get(client, keys, "/api/public/part-images", category_id=11, variant=A)
        assert sorted({i["part_num"] for i in bricks["images"]}) == ["3001", "3003", "3004"]
        page = _get(client, keys, "/api/public/part-images", limit=2, offset=1)
        assert (page["total"], len(page["images"])) == (6, 2)

    def test_pages_have_a_hard_limit(self, client, keys):
        for path, params in (
            ("/api/public/part-images", {"limit": 501}),
            ("/api/public/part-images/gaps", {"variant": A, "limit": 501}),
            ("/api/public/categories/11/images", {"limit": 101}),
        ):
            r = client.get(path, params=params, headers=_bearer(keys["read"]))
            assert r.status_code == 422, path

    def test_variants_with_counts(self, client, keys):
        assert _get(client, keys, "/api/public/part-images/variants")["variants"] == [
            {"variant": A, "images": 5, "parts": 4},
            {"variant": B, "images": 1, "parts": 1},
        ]

    def test_a_parts_images_by_either_number(self, client, keys):
        body = _get(client, keys, "/api/public/parts/3001/images")
        assert body["name"] == "Brick 2 x 4"
        assert sorted(i["theme"] for i in body["images"]) == ["dark", "light"]
        assert _get(client, keys, "/api/public/parts/4073/images")["part_num"] == "6141"
        assert _get(client, keys, "/api/public/parts/3001/images", variant=B)["images"] == []
        neutral = _get(client, keys, "/api/public/parts/3004/images")["images"][0]
        assert (neutral["color_id"], neutral["view"], neutral["theme"]) == (None, None, None)

    def test_a_known_part_without_images_is_an_empty_list(self, client, keys):
        r = client.get("/api/public/parts/3020/images", params={"variant": A}, headers=_bearer(keys["read"]))
        assert r.status_code == 200 and r.json()["images"] == []

    def test_unknown_part_and_category_are_404(self, client, keys):
        assert client.get("/api/public/parts/nope/images", headers=_bearer(keys["read"])).status_code == 404
        assert client.get("/api/public/categories/999/images", headers=_bearer(keys["read"])).status_code == 404

    def test_a_categorys_parts_with_their_images(self, client, keys):
        body = _get(client, keys, "/api/public/categories/11/images")
        assert body["category"] == {"id": 11, "name": "Bricks"}
        assert (body["parts_in_category"], body["parts_with_images"]) == (3, 3)
        assert [p["part_num"] for p in body["parts"]] == ["3001", "3003", "3004"]
        assert len(body["parts"][0]["images"]) == 2
        assert _get(client, keys, "/api/public/categories/14/images", variant=A)["parts"] == []

    def test_gaps_in_a_category_and_the_catalog(self, client, keys):
        plates = _get(client, keys, "/api/public/part-images/gaps", variant=A, category_id=14)
        assert (plates["parts_total"], plates["parts_with_images"], plates["parts_without_images"]) == (1, 0, 1)
        everything = _get(client, keys, "/api/public/part-images/gaps", variant=A)
        assert [p["part_num"] for p in everything["parts"]] == ["3020"]
        dark = _get(client, keys, "/api/public/part-images/gaps", variant=A, theme="dark")
        assert [p["part_num"] for p in dark["parts"]] == ["3003", "3004", "3020", "6141"]
        unknown = _get(client, keys, "/api/public/part-images/gaps", variant="none-yet")
        assert unknown["parts_without_images"] == 5

    def test_part_detail_carries_images_only_for_a_key_with_the_scope(self, client, keys):
        plain = _get(client, keys, "/api/public/parts/3001", key="parts")
        assert "images" not in plain
        both = _get(client, keys, "/api/public/parts/3001", key="both")
        assert len(both["images"]) == 2
        assert [i["variant"] for i in _get(client, keys, "/api/public/parts/3020", key="both")["images"]] == [B]
