"""Silo: what is playing, how big the library is, and a scan, through Silo's own API.

⚠️ Not through its Jellyfin-compatible listener, although nexdeck speaks
Jellyfin. That listener answers ``/Sessions`` with the plays of the key that
asks and nobody else's (``ListActiveForToken`` in ``internal/jellycompat``),
so "Now playing" would always be empty, and it has no library scan. The native
``/api/v2`` has all of it for an administrator's key.

Built from Silo's OpenAPI contract and source (Silo-Server/silo-server
``811b87e``, 17.12.2026), not run against a server; hence the beta. The
contract says ``/api/v2`` only locks with Silo 1.0.
"""

from __future__ import annotations

import re
from typing import Any

from .base import (
    AdapterError,
    Context,
    Field,
    ImagePath,
    base_url,
)
from .media_base import EVERYTHING, Library, MediaAdapter, Stream

#: A library id as Silo hands it out and takes it back: "a canonical positive
#: decimal string". Checked here so a stored option can never become a path.
LIBRARY_ID = re.compile(r"[1-9][0-9]{0,18}")

#: One part of a signed picture path: never "." or "..", so the key cannot
#: climb out of the artwork route.
_PART = r"/[A-Za-z0-9_-][A-Za-z0-9_.-]{0,127}"


class SiloAdapter(MediaAdapter):
    kind = "silo"
    beta = True
    label = "Silo"
    description = "What is playing on a Silo server, the size of its library, and a scan of a library."
    icon = "lucide:clapperboard"
    docs_url = "https://github.com/Silo-Server/silo-server/blob/main/docs/api-keys-api.md"
    keywords = ("media server",)
    fields = (
        Field("url", "URL", type="url", required=True, placeholder="http://silo:8090",
              help="The address of Silo's web interface, port 8090 by default. Not the Jellyfin port 8096."),
        Field("api_key", "API key", type="password", secret=True, required=True, placeholder="sa_…",
              help="An account key of an administrator, from Settings > API Keys. A profile key holds no admin role."),
        Field("insecure", "Ignore TLS errors", type="bool", default=False),
    )

    #: The posters Silo signs for the streams it lists. The signature in the
    #: address is what lets the picture through; the key goes along anyway.
    image_paths = (
        ImagePath(rf"/api/v2/artwork(?:{_PART}){{1,8}}", exp=r"[0-9]{1,12}", sig=r"[A-Za-z0-9_-]{1,128}"),
        ImagePath(rf"/api/v2/item-posters{_PART}", exp=r"[0-9]{1,12}", sig=r"[A-Za-z0-9_-]{1,128}"),
    )

    # -- plumbing ----------------------------------------------------------------

    def _headers(self, config: dict[str, Any]) -> dict[str, str]:
        return {"Authorization": f"Bearer {config.get('api_key') or ''}", "Accept": "application/json"}

    def image_headers(self, config: dict[str, Any]) -> dict[str, str]:
        return self._headers(config)

    async def _get(self, config: dict[str, Any], ctx: Context, path: str,
                   params: dict[str, Any] | None = None, cache: float = 5) -> Any:
        return await ctx.get_json(f"{base_url(config)}/api/v2{path}", headers=self._headers(config), params=params,
                                  verify=not config.get("insecure"), cache_seconds=cache)

    async def test(self, config: dict[str, Any], ctx: Context) -> str:
        # ⚠️ An admin route on purpose: every card but the library list needs
        # an administrator's key, and a test that passed with a viewer's key
        # would leave the operator with three grey cards and no reason.
        build = await self._get(config, ctx, "/admin/system/build", cache=0)
        shown = str((build or {}).get("display") or "").strip()
        return f"Silo {shown}." if shown else "Silo answers."

    # -- streams and library (the shared media shape) ----------------------------

    async def sessions(self, config: dict[str, Any], ctx: Context) -> list[Stream]:
        payload = await self._get(config, ctx, "/admin/sessions", params={"limit": 200})
        streams = []
        for row in (payload or {}).get("items") or []:
            if not isinstance(row, dict):
                continue
            title = str(row.get("media_title") or "?")
            if row.get("media_type") == "episode" and row.get("series_title"):
                title = (f"{row['series_title']} S{int(row.get('season_number') or 0):02d}"
                         f"E{int(row.get('episode_number') or 0):02d}")
            method = str(row.get("effective_play_method") or row.get("play_method") or "")
            transcoding = method == "transcode"
            quality = str((row.get("target_resolution") if transcoding else row.get("source_video_resolution")) or "")
            device = str(row.get("client_label") or row.get("client_name") or row.get("device_platform") or "")
            user = str(row.get("profile_name") or row.get("username") or "")
            how = "Transcode" if transcoding else ("Direct play" if method else "")
            duration = float(row.get("file_duration") or 0)
            position = float(row.get("position_seconds") or 0)
            streams.append(Stream(
                title=title,
                subtitle=" · ".join(part for part in (user, device, quality, how) if part),
                user=user,
                progress=min(100.0, 100.0 * position / duration) if duration > 0 else 0.0,
                remaining_seconds=max(0.0, duration - position) if duration > 0 else None,
                paused=bool(row.get("is_paused")),
                transcoding=transcoding,
                art=self._art(row.get("poster_url")),
            ))
        return streams

    def _art(self, poster: Any) -> str:
        """A poster Silo signed on this server; a direct address of an object store is left out."""
        text = str(poster or "")
        return f"proxy:{text}" if text.startswith("/api/v2/") else ""

    async def counts(self, config: dict[str, Any], ctx: Context) -> dict[str, int]:
        stats = await self._get(config, ctx, "/admin/stats", cache=600) or {}
        return {
            "Movies": int(stats.get("total_movies") or 0),
            "Series": int(stats.get("total_shows") or 0),
            "Items": int(stats.get("total_items") or 0),
        }

    # -- the libraries, and looking for new files in one -----------------------

    async def library_list(self, config: dict[str, Any], ctx: Context) -> list[Library]:
        """⚠️ No counts and no scan state: Silo's library list carries neither,
        and asking per library would cost a request for each row every two minutes."""
        payload = await self._get(config, ctx, "/libraries", cache=120)
        return [
            Library(id=str(one["id"]), name=str(one.get("name") or "Library"), kind=str(one.get("type") or ""))
            for one in (payload or {}).get("items") or []
            if isinstance(one, dict) and LIBRARY_ID.fullmatch(str(one.get("id") or "")) and one.get("enabled", True)
        ]

    async def rescan(self, config: dict[str, Any], target: str, ctx: Context) -> str:
        """``POST /scan`` takes one library; "all" asks once for each enabled one."""
        if target == EVERYTHING:
            ids = [one.id for one in await self.library_list(config, ctx)]
        elif LIBRARY_ID.fullmatch(target):
            ids = [target]
        else:
            raise AdapterError("That is not a library of this server.", code="bad_library")
        for library_id in ids:
            await ctx.request("POST", f"{base_url(config)}/api/v2/scan", headers=self._headers(config),
                              json_body={"library_id": library_id}, verify=not config.get("insecure"), timeout=20.0)
        return "Silo is looking for new files." if target == EVERYTHING else "Silo is reading that library."


ADAPTER = SiloAdapter()
