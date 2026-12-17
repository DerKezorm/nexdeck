"""Silo, against answers in the form of its OpenAPI contract (contracts/api/v2/openapi.json, silo-server 811b87e, 17.12.2026)."""

from __future__ import annotations

import json

import httpx
import pytest
import respx

from app.adapters import get_adapter
from app.adapters.base import AdapterError, AuthFailed, Context
from app.adapters.media_base import EVERYTHING

SILO = "http://silo.example.com:8090"
API = f"{SILO}/api/v2"
CONFIG = {"url": SILO, "api_key": "sa_made_up_key"}

EPISODE = {
    "session_id": "41", "media_type": "episode", "media_title": "The Harbour", "series_title": "Harbour Lights",
    "season_number": 3, "episode_number": 4, "username": "alex", "profile_name": "Alex", "client_label": "Living room TV",
    "play_method": "transcode", "effective_play_method": "transcode", "target_resolution": "1080p",
    "source_video_resolution": "2160p", "position_seconds": 600.0, "file_duration": 2400, "is_paused": False,
    "poster_url": "/api/v2/artwork/items/42/poster/w342.webp?exp=1795503600&sig=AbC-d_9xYz0123456789ab",
}
FILM = {
    "session_id": "42", "media_type": "movie", "media_title": "Orbital", "username": "sam", "client_name": "Silo Web",
    "play_method": "direct_play", "source_video_resolution": "720p", "position_seconds": 30.0, "file_duration": None,
    "is_paused": True, "poster_url": "https://bucket.example.com/posters/orbital.webp?X-Amz-Signature=abc",
}
LIBRARIES = [
    {"id": "1", "name": "Films", "type": "movie", "enabled": True},
    {"id": "2", "name": "Series", "type": "show", "enabled": True},
    {"id": "3", "name": "Old", "type": "movie", "enabled": False},
    {"id": "../admin", "name": "Bent", "type": "movie", "enabled": True},
]


@pytest.fixture
def ctx() -> Context:
    return Context(httpx.AsyncClient(), integration_id=1, widget_id=1, cache={})


@respx.mock
async def test_now_playing_lists_every_stream_with_an_administrators_key(ctx: Context) -> None:
    route = respx.get(f"{API}/admin/sessions").mock(return_value=httpx.Response(200, json={"items": [EPISODE, FILM], "page": {"has_more": False}}))
    data = await get_adapter("silo").fetch("nowplaying", CONFIG, {"limit": 6}, ctx)
    asked = route.calls.last.request
    assert asked.headers["Authorization"] == "Bearer sa_made_up_key"
    assert asked.url.params["limit"] == "200"
    first, second = data.items
    assert first["title"] == "Harbour Lights S03E04"
    assert first["subtitle"] == "Alex · Living room TV · 1080p · Transcode"
    assert first["progress"] == 25.0 and first["remaining"] and first["state"] == "playing"
    assert first["art"] == "proxy:/api/v2/artwork/items/42/poster/w342.webp?exp=1795503600&sig=AbC-d_9xYz0123456789ab"
    assert second["title"] == "Orbital"
    assert second["subtitle"] == "sam · Silo Web · 720p · Direct play"
    assert second["state"] == "paused" and second["progress"] == 0.0 and second["remaining"] == ""
    # A direct address of an object store is not Silo's to proxy, and nothing else is either.
    assert second["art"] == ""
    assert data.secondary == [{"label": "Streams", "value": 2}, {"label": "Transcoding", "value": 1}]


@respx.mock
async def test_the_library_card_counts_from_the_dashboard_figures(ctx: Context) -> None:
    respx.get(f"{API}/admin/sessions").mock(return_value=httpx.Response(200, json={"items": [EPISODE], "page": {"has_more": False}}))
    respx.get(f"{API}/admin/stats").mock(return_value=httpx.Response(200, json={
        "total_movies": 1284, "total_shows": 96, "total_items": 1502, "total_files": 9000, "active_streams": 1}))
    data = await get_adapter("silo").fetch("library", CONFIG, {}, ctx)
    assert data.primary == {"label": "Movies", "value": 1284}
    assert data.secondary == [{"label": "Series", "value": 96}, {"label": "Items", "value": 1502}, {"label": "Playing", "value": 1}]


@respx.mock
async def test_the_libraries_card_shows_enabled_libraries_with_a_scan_each(ctx: Context) -> None:
    respx.get(f"{API}/libraries").mock(return_value=httpx.Response(200, json={"items": LIBRARIES, "page": {"has_more": False}}))
    data = await get_adapter("silo").fetch("libraries", CONFIG, {}, ctx)
    assert [(row["id"], row["title"], row["subtitle"]) for row in data.items] == [("1", "Films", "movie"), ("2", "Series", "show")]
    assert all(row["actions"][0].params == {"library": row["id"]} for row in data.items)


@respx.mock
async def test_a_scan_of_one_library_posts_its_id(ctx: Context) -> None:
    route = respx.post(f"{API}/scan").mock(return_value=httpx.Response(202, json={"library_id": "2", "mode": "library", "status": "accepted"}))
    said = await get_adapter("silo").action("libraries", "rescan", {"library": "2"}, CONFIG, {}, ctx)
    assert said == "Silo is reading that library."
    assert json.loads(route.calls.last.request.content) == {"library_id": "2"}
    assert route.calls.last.request.headers["Authorization"] == "Bearer sa_made_up_key"


@respx.mock
async def test_a_scan_of_everything_asks_once_for_each_enabled_library(ctx: Context) -> None:
    respx.get(f"{API}/libraries").mock(return_value=httpx.Response(200, json={"items": LIBRARIES, "page": {"has_more": False}}))
    route = respx.post(f"{API}/scan").mock(return_value=httpx.Response(202, json={"status": "accepted"}))
    said = await get_adapter("silo").action("libraries", "rescan", {"library": EVERYTHING}, CONFIG, {}, ctx)
    assert said == "Silo is looking for new files."
    assert [json.loads(call.request.content) for call in route.calls] == [{"library_id": "1"}, {"library_id": "2"}]


@respx.mock
@pytest.mark.parametrize("target", ["../admin", "0", "1/2", "abc", "1?x=1"])
async def test_a_scan_of_something_that_is_no_library_id_asks_nothing(ctx: Context, target: str) -> None:
    route = respx.post(f"{API}/scan").mock(return_value=httpx.Response(202, json={}))
    with pytest.raises(AdapterError) as refused:
        await get_adapter("silo").action("libraries", "rescan", {"library": target}, CONFIG, {}, ctx)
    assert refused.value.code == "bad_library"
    assert not route.called


@respx.mock
async def test_the_connection_test_names_the_build_from_an_admin_route(ctx: Context) -> None:
    route = respx.get(f"{API}/admin/system/build").mock(return_value=httpx.Response(200, json={
        "available": True, "build_number": 812, "display": "0.9.4 (812)", "dirty": False, "revision": "811b87e"}))
    assert await get_adapter("silo").test(CONFIG, ctx) == "Silo 0.9.4 (812)."
    assert route.calls.last.request.headers["Authorization"] == "Bearer sa_made_up_key"


@respx.mock
@pytest.mark.parametrize("status", [401, 403])
async def test_a_key_that_is_refused_or_no_administrators_is_a_refusal(ctx: Context, status: int) -> None:
    respx.get(f"{API}/admin/system/build").mock(return_value=httpx.Response(status, json={"type": "permission_denied"}))
    with pytest.raises(AuthFailed):
        await get_adapter("silo").test(CONFIG, ctx)


def _silo_resolver(ctx: Context):
    """The collector's resolver, handing out one Silo as connection 3."""

    async def resolve(integration_id: int):
        if integration_id != 3:
            raise AdapterError("no such integration", code="no_integration")
        return get_adapter("silo"), CONFIG, ctx

    return resolve


@respx.mock
@pytest.mark.parametrize(("target", "scanned"), [("2", ["2"]), ("3", None), ("99", None)])
async def test_a_button_scans_only_a_library_silo_lists_as_enabled(ctx: Context, target: str, scanned: list[str] | None) -> None:
    respx.get(f"{API}/libraries").mock(return_value=httpx.Response(200, json={"items": LIBRARIES, "page": {"has_more": False}}))
    scan = respx.post(f"{API}/scan").mock(return_value=httpx.Response(202, json={"status": "accepted"}))
    ctx.resolve_integration = _silo_resolver(ctx)
    button = {"kind": "action", "service": "3", "deed": "rescan", "target": target}
    if scanned is None:
        with pytest.raises(AdapterError) as refused:
            await get_adapter("core").action("button", "rescan", {"target": target}, {}, button, ctx)
        assert refused.value.code == "no_such_target"
        assert not scan.called
    else:
        await get_adapter("core").action("button", "rescan", {"target": target}, {}, button, ctx)
        assert [json.loads(call.request.content)["library_id"] for call in scan.calls] == scanned
