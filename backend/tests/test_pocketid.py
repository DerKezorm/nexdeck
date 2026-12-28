"""Pocket ID, against the answers of a live Pocket ID 2.14.0 (11.09.2026) and 3.5.0 (28.12.2026)."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx
import pytest
import respx

from app.adapters import get_adapter
from app.adapters.base import AdapterError, AuthFailed, Context, Unreachable
from app.adapters.pocketid import PocketIdAdapter

FIXTURES = Path(__file__).parent / "fixtures"
PI = "http://pocket-id.example.com:1411"
CONFIG = {"url": PI, "api_key": "made-up-key"}
#: Ten minutes after the two measured sign-ins.
NOW = datetime(2026, 9, 11, 21, 56, 34, tzinfo=UTC).timestamp()


def fixture(name: str) -> Any:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


SIGNINS = fixture("pocketid_signins.json")
USERS = fixture("pocketid_users.json")
SIGNINS_3 = fixture("pocketid3_signins.json")
USERS_3 = fixture("pocketid3_users.json")
#: Measured: what each version says to the other one's paths, whatever the key.
NOT_FOUND = {"error": "API endpoint not found"}


def gone(path: str) -> respx.Route:
    return respx.get(f"{PI}{path}").mock(return_value=httpx.Response(404, json=NOT_FOUND))


def there(path: str, answer: Any) -> respx.Route:
    return respx.get(f"{PI}{path}").mock(return_value=httpx.Response(200, json=answer))


@pytest.fixture
def ctx() -> Context:
    return Context(httpx.AsyncClient(), integration_id=1, widget_id=1, cache={})


def _rows(data: Any) -> list[tuple[Any, ...]]:
    return [(row["title"], row["subtitle"], row["value"]) for row in data.items]


def test_recent_sign_ins_with_how_and_where() -> None:
    data = PocketIdAdapter._signins(SIGNINS, NOW)
    # ⚠️ Measured: "python-httpx on  " is what Pocket ID makes of a client without an operating system.
    assert _rows(data) == [("alice", "Login code · Internal network · python-httpx", "10 min"),
                           ("bob", "Login code · Internal network · python-httpx", "10 min")]
    assert data.secondary == [{"label": "Sign-ins", "value": 2}] and data.status == "ok"


def test_the_newest_first_and_only_sign_ins() -> None:
    remote = {**SIGNINS["data"][0], "event": "REMOTE_SIGN_IN", "username": "dana", "country": "Germany", "city": "Berlin",
              "device": "Safari on iOS", "createdAt": "2026-09-11T21:55:34Z"}
    passkey = {**SIGNINS["data"][1], "event": "SIGN_IN", "username": "erin", "country": "unknown", "city": "unknown",
               "device": "Firefox on Linux", "createdAt": "2026-09-11T20:56:34Z"}
    added = {**SIGNINS["data"][1], "event": "PASSKEY_ADDED", "username": "frank", "createdAt": "2026-09-11T21:56:00Z"}
    data = PocketIdAdapter._signins({"data": [*SIGNINS["data"], passkey, added, remote], "pagination": {"totalItems": 4}}, NOW)
    assert _rows(data) == [
        ("dana", "Other device · Berlin, Germany · Safari on iOS", "1 min"),
        ("alice", "Login code · Internal network · python-httpx", "10 min"),
        ("bob", "Login code · Internal network · python-httpx", "10 min"),
        ("erin", "Passkey · Firefox on Linux", "1 h"),
    ]
    assert PocketIdAdapter._signins({"data": []}, NOW).meta["empty"] == "Nobody has signed in yet."


def test_the_overview_leaves_the_static_api_user_out() -> None:
    """⚠️ Measured: STATIC_API_KEY adds an administrator called Static API User to the list."""
    data = PocketIdAdapter._summary(USERS["data"])
    assert data.primary == {"label": "Users", "value": 3}
    assert data.secondary == [{"label": "Administrators", "value": 1}, {"label": "Disabled", "value": 1}]
    assert data.metrics == {"users": 3.0}


@respx.mock
async def test_the_sign_in_card_asks_for_sign_in_events_newest_first(ctx: Context) -> None:
    gone("/api/admin/audit-logs")
    route = there("/api/audit-logs/all", SIGNINS)
    data = await get_adapter("pocketid").fetch("signins", CONFIG, {"limit": 500}, ctx)
    params = dict(route.calls.last.request.url.params)
    assert params == {"sort[column]": "createdAt", "sort[direction]": "desc", "pagination[limit]": "100",
                      "filters[event][0]": "SIGN_IN", "filters[event][1]": "TOKEN_SIGN_IN", "filters[event][2]": "REMOTE_SIGN_IN"}
    assert route.calls.last.request.headers["X-API-KEY"] == "made-up-key"
    assert [row["title"] for row in data.items] == ["alice", "bob"]


@respx.mock
async def test_the_overview_asks_for_the_users(ctx: Context) -> None:
    gone("/api/admin/users")
    route = there("/api/users", USERS)
    data = await get_adapter("pocketid").fetch("summary", CONFIG, {}, ctx)
    assert route.calls.last.request.url.params["pagination[limit]"] == "100"
    assert data.primary["value"] == 3


@respx.mock
async def test_a_rejected_key_and_a_key_that_is_not_an_administrators(ctx: Context) -> None:
    respx.get(f"{PI}/api/admin/users").mock(return_value=httpx.Response(401, json={"error": "You are not signed in", "code": "not_signed_in"}))
    with pytest.raises(AuthFailed) as rejected:
        await get_adapter("pocketid").fetch("summary", CONFIG, {}, ctx)
    assert "rejected" in rejected.value.message
    respx.get(f"{PI}/api/admin/users").mock(return_value=httpx.Response(403, json={"status": 403, "code": "forbidden", "details": {"required_scope": "users:read"}}))
    # A context of its own: the first answer is kept for the card's five minutes, refusal or not.
    fresh = Context(httpx.AsyncClient(), integration_id=1, widget_id=1, cache={})
    with pytest.raises(AuthFailed) as not_admin:
        await get_adapter("pocketid").fetch("summary", CONFIG, {}, fresh)
    assert "administrator" in not_admin.value.message and "users:read" in not_admin.value.message
    respx.get(f"{PI}/api/admin/audit-logs").mock(return_value=httpx.Response(403, json={"status": 403, "code": "forbidden", "details": {"required_scope": "audit-logs:read"}}))
    with pytest.raises(AuthFailed) as no_log:
        await get_adapter("pocketid").fetch("signins", CONFIG, {}, fresh)
    assert "audit-logs:read" in no_log.value.message


@respx.mock
async def test_the_web_interface_instead_of_the_api(ctx: Context) -> None:
    """⚠️ Measured: an address that is not the API answers 200 with the web page."""
    respx.get(f"{PI}/api/admin/users").mock(return_value=httpx.Response(200, text="<!doctype html><html></html>"))
    with pytest.raises(AdapterError) as page:
        await get_adapter("pocketid").fetch("summary", CONFIG, {}, ctx)
    assert page.value.code == "not_json"
    there("/api/admin/audit-logs", {"status": "ok"})
    with pytest.raises(AdapterError) as wrong:
        await get_adapter("pocketid").fetch("signins", CONFIG, {}, ctx)
    assert wrong.value.code == "not_pocketid"
    gone("/api/admin/audit-logs")
    gone("/api/audit-logs/all")
    fresh = Context(httpx.AsyncClient(), integration_id=1, widget_id=1, cache={})
    with pytest.raises(AdapterError) as missing:
        await get_adapter("pocketid").fetch("signins", CONFIG, {}, fresh)
    assert missing.value.code == "http_error"


@respx.mock
async def test_a_pocket_id_that_does_not_answer(ctx: Context) -> None:
    respx.get(f"{PI}/api/admin/users").mock(side_effect=httpx.ConnectError("refused"))
    with pytest.raises(Unreachable):
        await get_adapter("pocketid").fetch("summary", CONFIG, {}, ctx)


@respx.mock
async def test_the_connection_test(ctx: Context) -> None:
    respx.get(f"{PI}/api/version/current").mock(return_value=httpx.Response(200, json={"currentVersion": "2.14.0"}))
    gone("/api/admin/users")
    there("/api/users", USERS)
    assert await get_adapter("pocketid").test(CONFIG, ctx) == "Pocket ID 2.14.0 answers with 3 users."


# -- Pocket ID 3 (#92) -------------------------------------------------------


@respx.mock
async def test_pocket_id_3_answers_both_cards_and_the_connection_test(ctx: Context) -> None:
    there("/api/version/current", {"currentVersion": "3.5.0"})
    users = there("/api/admin/users", USERS_3)
    log = there("/api/admin/audit-logs", SIGNINS_3)
    old = [gone("/api/users"), gone("/api/audit-logs/all")]
    adapter = get_adapter("pocketid")
    assert await adapter.test(CONFIG, ctx) == "Pocket ID 3.5.0 answers with 3 users."
    overview = await adapter.fetch("summary", CONFIG, {}, ctx)
    assert overview.primary["value"] == 3
    assert overview.secondary == [{"label": "Administrators", "value": 1}, {"label": "Disabled", "value": 1}]
    signins = await adapter.fetch("signins", CONFIG, {}, ctx)
    assert sorted(row["title"] for row in signins.items) == ["alice", "bob"]
    assert signins.items[0]["subtitle"] == "Login code · Internal network · Firefox on Linux x86_64"
    assert signins.secondary == [{"label": "Sign-ins", "value": 2}]
    assert users.calls.last.request.url.params["pagination[limit]"] == "100"
    assert log.calls.last.request.url.params["filters[event][0]"] == "SIGN_IN"
    assert not any(route.called for route in old)


@respx.mock
async def test_the_paths_of_pocket_id_2_are_remembered_for_both_cards(ctx: Context) -> None:
    new = [gone("/api/admin/users"), gone("/api/admin/audit-logs")]
    there("/api/users", USERS)
    there("/api/audit-logs/all", SIGNINS)
    adapter = get_adapter("pocketid")
    await adapter.fetch("summary", CONFIG, {}, ctx)
    await adapter.fetch("signins", CONFIG, {}, ctx)
    assert [route.call_count for route in new] == [1, 0]
    # Another Pocket ID is asked for itself.
    other = "http://other.example.com:1411"
    elsewhere = respx.get(f"{other}/api/admin/users").mock(return_value=httpx.Response(200, json=USERS_3))
    await adapter.fetch("summary", {**CONFIG, "url": other}, {}, ctx)
    assert elsewhere.called


@respx.mock
async def test_a_pocket_id_upgraded_under_a_running_nexdeck(ctx: Context) -> None:
    adapter = get_adapter("pocketid")
    new, old = gone("/api/admin/audit-logs"), there("/api/audit-logs/all", SIGNINS)
    await adapter.fetch("signins", CONFIG, {"limit": 5}, ctx)
    new.mock(return_value=httpx.Response(200, json=SIGNINS_3))
    old.mock(return_value=httpx.Response(404, json=NOT_FOUND))
    # Other limits, so that no answer comes from the cache.
    assert len((await adapter.fetch("signins", CONFIG, {"limit": 6}, ctx)).items) == 2
    await adapter.fetch("signins", CONFIG, {"limit": 7}, ctx)
    assert old.call_count == 2
