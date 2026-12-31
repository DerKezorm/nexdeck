"""Reachability checks: HTTP, TCP and ping, with outages.

One loop wakes every few seconds and runs every check that is due. A failed
check marks ``down_since``; once a target has been down longer than the
threshold an outage is opened and announced, and the recovery closes it.
"""

from __future__ import annotations

import asyncio
import errno
import ipaddress
import logging
import platform
import socket
import ssl
import time
from datetime import UTC, datetime
from urllib.parse import urlsplit

import httpx
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from ..adapters.base import AdapterError, guard_member_target, outbound_client
from ..config import get_settings
from ..db import db_session
from ..models import HealthCheck, Outage, Page, Widget, utcnow
from . import chronicle, dependencies, history, maintenance, notify
from .sse import board_topic, hub

logger = logging.getLogger("nexdeck.health")

WAKE_SECONDS = 5
PARALLEL = 16
#: Between the starts of two checks of one round.
#:
#: ⚠️ Every check of a round used to start in the same instant, sixteen at
#: once. Measured on 02.10.2026 on a Synology with 27 HTTP checks: 26 went to
#: the home address, one (Home Assistant) to a server outside, and that server
#: broke the TLS handshake off in the burst (``SSLEOFError``), four rounds out
#: of four, while the same check alone, first, or one second later answered
#: four times out of four. The tile stayed red for a service that was up.
#: Spread like this, a round of thirty checks takes six seconds of its minute.
STAGGER_SECONDS = 0.2
#: After a failure to connect, one more try this much later before a check
#: counts as down: a connection refused once in a busy moment is not an outage.
RETRY_SECONDS = 1.0


_clients: dict[bool, httpx.AsyncClient] = {}


def http_client(insecure: bool) -> httpx.AsyncClient:
    """One client per TLS mode, kept for the life of the process.

    A fresh client builds a TLS context and loads the CA bundle, which costs
    about a second on Windows. Measured as latency, that made a LAN service
    look a second away.
    """
    client = _clients.get(insecure)
    if client is None or client.is_closed:
        # ⚠️ With the member rule on every hop. Whoever may edit a board sets
        # the address of a check, and a redirect from a server of their own
        # led on to 127.0.0.1 past the check on the first address.
        client = outbound_client(member=True, verify=not insecure, follow_redirects=True, headers={"User-Agent": "nexdeck-check"})
        _clients[insecure] = client
    return client


async def check_http(target: str, timeout: float, expect_status: int, insecure: bool) -> tuple[bool, int, str]:
    try:
        guard_member_target(target)
    except AdapterError as barred:
        return False, 0, barred.message
    for attempt in (1, 2):
        started = time.perf_counter()
        try:
            response = await http_client(insecure).get(target, timeout=timeout)
        except AdapterError as barred:
            return False, int((time.perf_counter() - started) * 1000), barred.message
        except httpx.ConnectError as error:
            if attempt == 1:
                await asyncio.sleep(RETRY_SECONDS)
                continue
            return False, int((time.perf_counter() - started) * 1000), reason(error)
        except httpx.HTTPError as error:
            return False, int((time.perf_counter() - started) * 1000), reason(error)
        break
    latency = int((time.perf_counter() - started) * 1000)
    if expect_status:
        return response.status_code == expect_status, latency, f"HTTP {response.status_code}"
    # Anything the server answered with, short of a server error, counts as
    # reachable: 401 from a login page still proves the service is up.
    return response.status_code < 500, latency, f"HTTP {response.status_code}"


def reason(error: BaseException) -> str:
    """Why a request failed, in words a person can act on.

    ⚠️ The check used to keep only the class name, ``ConnectError``, which is
    the same for a refused port, a name nobody knows, a certificate nobody
    trusts and a handshake the other side broke off. On 02.10.2026 that cost an
    hour of looking in the wrong place: the cause sat three exceptions down.
    """
    chain: list[BaseException] = []
    waiting: list[BaseException] = [error]
    # Both links, and each exception once: httpx wraps httpcore, which wraps
    # anyio, which wraps ssl, some with ``from`` and some without.
    while waiting and len(chain) < 12:
        current = waiting.pop(0)
        if any(current is seen for seen in chain):
            continue
        chain.append(current)
        waiting.extend(link for link in (current.__cause__, current.__context__) if link is not None)
    for cause in chain:
        if isinstance(cause, ssl.SSLCertVerificationError):
            return "The certificate is not trusted."
        if isinstance(cause, ssl.SSLError):
            return "The TLS handshake was broken off."
        if isinstance(cause, socket.gaierror):
            return "The name was not found."
        if isinstance(cause, ConnectionRefusedError):
            return "The connection was refused."
        if isinstance(cause, OSError) and cause.errno in (errno.EHOSTUNREACH, errno.ENETUNREACH):
            return "The host cannot be reached."
    if isinstance(error, httpx.TimeoutException):
        return "No answer in time."
    return error.__class__.__name__


def _as_url(host: str) -> str:
    """A host as the guard reads it. ⚠️ An IPv6 address without brackets would be cut at its first colon."""
    host = host.strip()
    try:
        return f"http://[{ipaddress.IPv6Address(host)}]"
    except ValueError:
        return f"http://{host}"


async def check_tcp(target: str, timeout: float) -> tuple[bool, int, str]:
    host, _, port = target.rpartition(":")
    if not host or not port.isdigit():
        return False, 0, "Expected host:port"
    # ⚠️ These two do not go through httpx, so the client hook never sees them.
    # The address of a check is set by anyone who may edit the board.
    try:
        guard_member_target(_as_url(host))
    except AdapterError as barred:
        return False, 0, barred.message
    started = time.perf_counter()
    try:
        _, writer = await asyncio.wait_for(asyncio.open_connection(host.strip("[]"), int(port)), timeout)
    except (OSError, TimeoutError) as error:
        return False, int((time.perf_counter() - started) * 1000), error.__class__.__name__
    writer.close()
    return True, int((time.perf_counter() - started) * 1000), "open"


async def check_ping(target: str, timeout: float) -> tuple[bool, int, str]:
    try:
        guard_member_target(_as_url(target))
    except AdapterError as barred:
        return False, 0, barred.message
    count_flag = "-n" if platform.system() == "Windows" else "-c"
    wait_flag = "-w" if platform.system() == "Windows" else "-W"
    wait_value = str(int(timeout * 1000)) if platform.system() == "Windows" else str(int(timeout))
    started = time.perf_counter()
    try:
        process = await asyncio.create_subprocess_exec(
            "ping", count_flag, "1", wait_flag, wait_value, target,
            stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL,
        )
        code = await asyncio.wait_for(process.wait(), timeout + 2)
    except NotImplementedError:
        # Windows with the selector event loop cannot spawn processes.
        return False, 0, "Ping is not available on this system; use an HTTP or TCP check."
    except (OSError, TimeoutError) as error:
        return False, int((time.perf_counter() - started) * 1000), error.__class__.__name__
    return code == 0, int((time.perf_counter() - started) * 1000), "reply" if code == 0 else "no reply"


def shape_target(kind: str, address: str) -> str:
    """An address as the probe needs it: the URL for HTTP, host:port for TCP, the host for ping.

    ⚠️ The settings sheet sends the tile's link as the target when the Target
    field is left empty, and the link is a URL. TCP read ``http://nas:7878``
    as the host ``http://nas`` and failed on the name, ping pinged the whole
    string, and the dot stayed red for a service that was up. Shaped here, at
    every check, so the checks already saved that way are right too. Issue #17.
    """
    address = address.strip()
    if kind == "http":
        return address
    if "://" not in address:
        host, _, port = address.rpartition(":")
        # host:port typed into a ping check; a bare IPv6 address has more colons and stays whole.
        if kind == "ping" and host and ":" not in host and port.isdigit():
            return host
        return address
    parsed = urlsplit(address)
    host = parsed.hostname or ""
    if kind == "ping" or not host:
        return host
    try:
        port = parsed.port or (443 if parsed.scheme == "https" else 80)
    except ValueError:
        return address
    return f"[{host}]:{port}" if ":" in host else f"{host}:{port}"


def service_target(kind: str, widget: Widget | None, db=None) -> str:  # noqa: ANN001
    """The address of a widget's app or integration, shaped for the check: the URL, host:port, or the host."""
    if widget is not None and db is not None:
        from . import apps as apps_service

        app = apps_service.followed(db, widget)
        if app is not None:
            url = apps_service.check_address(app, str((widget.options or {}).get("address") or ""))
            if kind == "http" or not url:
                return url
            return shape_target(kind, url)
    if widget is None or widget.integration is None:
        return ""
    from ..adapters import adapter_or_missing
    from ..adapters.defined import MissingAdapter
    from .integrations import resolve_config

    try:
        adapter = adapter_or_missing(widget.integration.kind)
        if isinstance(adapter, MissingAdapter):
            # An own kind that was deleted (KARTEN-3 EC-6): the tile shows "integration missing", the check has no target and no word to say.
            return ""
        url = adapter.check_address(resolve_config(widget.integration))
    except Exception:
        # ⚠️ One connection whose secret cannot be read used to raise out of
        # the list comprehension that builds the whole round, and then no
        # check ran at all, for anyone, until the next restart. A target this
        # code cannot work out is one tile without a check, nothing more.
        logger.warning("The address of widget %s could not be worked out for its check.", widget.id, exc_info=True)
        return ""
    if kind == "http" or not url:
        return url
    return shape_target(kind, url if "://" in url else f"http://{url}")


async def run_check(check: HealthCheck) -> tuple[bool, int, str]:
    timeout = float(check.timeout_seconds or 5)
    if check.kind == "tcp":
        return await check_tcp(shape_target("tcp", check.target or ""), timeout)
    if check.kind == "ping":
        return await check_ping(shape_target("ping", check.target or ""), timeout)
    return await check_http(check.target, timeout, check.expect_status or 0, check.insecure)


class HealthService:
    def __init__(self) -> None:
        self.running = False
        self._task: asyncio.Task[None] | None = None
        self._next_due: dict[int, float] = {}

    async def start(self) -> None:
        self.running = True
        self._task = asyncio.create_task(self._loop(), name="health")

    async def stop(self) -> None:
        self.running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except (asyncio.CancelledError, Exception):
                pass

    def reset(self, check_id: int) -> None:
        self._next_due.pop(check_id, None)

    async def _loop(self) -> None:
        while self.running:
            try:
                await self.run_due()
            except Exception:  # noqa: BLE001
                logger.exception("Health loop failed.")
            await asyncio.sleep(WAKE_SECONDS)

    async def run_due(self, force: bool = False) -> None:
        now = time.monotonic()
        with db_session() as db:
            checks = list(db.scalars(
                select(HealthCheck).options(selectinload(HealthCheck.widget).selectinload(Widget.integration)).where(HealthCheck.enabled.is_(True))
            ))
            due = [c for c in checks if force or self._next_due.get(c.id, 0) <= now]
            # A check without a target follows its widget's integration, read afresh every time.
            snapshot = [(c.id, c.kind, c.target or service_target(c.kind, c.widget, db), c.timeout_seconds, c.expect_status, c.insecure, c.interval_seconds) for c in due]
        # ⚠️ A check whose address cannot be worked out yet is not a service
        # that is down. It used to run against the empty string, which fails
        # the way an unreachable host fails, so an outage was opened and every
        # administrator was told. The usual way in: an app tile on a
        # Wake-on-LAN connection, which has no address field at all.
        without_address = [row for row in snapshot if not str(row[2] or "").strip()]
        snapshot = [row for row in snapshot if str(row[2] or "").strip()]
        for row in without_address:
            self._next_due[row[0]] = time.monotonic() + max(5, row[6] or get_settings().health_interval_seconds)
            self._announce(await asyncio.to_thread(self._no_address, row[0]))
        if not snapshot:
            return
        semaphore = asyncio.Semaphore(PARALLEL)

        async def one(row: tuple, place: int) -> None:
            check_id, kind, target, timeout, expect, insecure, interval = row
            await asyncio.sleep(place * STAGGER_SECONDS)
            async with semaphore:
                probe = HealthCheck(id=check_id, kind=kind, target=target, timeout_seconds=timeout,
                                    expect_status=expect, insecure=insecure)
                try:
                    ok, latency, detail = await run_check(probe)
                except Exception as error:  # noqa: BLE001 - one broken check must not stop the others
                    logger.warning("Check %s (%s) failed: %s", check_id, kind, error.__class__.__name__)
                    ok, latency, detail = False, 0, f"Check failed: {error.__class__.__name__}"
            self._next_due[check_id] = time.monotonic() + max(5, interval or get_settings().health_interval_seconds)
            # ⚠️ The writing goes into a thread, the telling stays here. Writing
            # a result also reads a day of history to redraw the tile's bars,
            # and that ran on the event loop once per check per interval. The
            # telling cannot follow it: ``hub.publish`` fills asyncio queues,
            # which is only safe on the loop they belong to.
            self._announce(await asyncio.to_thread(self._write, check_id, ok, latency, detail))

        await asyncio.gather(*(one(row, place) for place, row in enumerate(snapshot)))

    def _no_address(self, check_id: int) -> tuple[int | None, dict, tuple[str, str, str, str, int | None, str | None] | None]:
        """Unknown, not down: no result, no outage, no message."""
        with db_session() as db:
            check = db.scalar(select(HealthCheck).options(selectinload(HealthCheck.widget)).where(HealthCheck.id == check_id))
            if check is None or check.widget is None:
                return None, {}, None
            check.last_ok = None
            check.last_error = "No address to check yet."
            check.down_since = None
            page = db.get(Page, check.widget.page_id)
            board_id = page.board_id if page else None
            payload = {
                "check_id": check.id, "widget_id": check.widget_id, "ok": None, "latency_ms": 0,
                "detail": check.last_error, "down_since": None, "changed": False, "bars": None,
            }
        return board_id, payload, None

    def _record(self, check_id: int, ok: bool, latency: int, detail: str) -> None:
        """Write the result and tell whoever is listening, in one call."""
        self._announce(self._write(check_id, ok, latency, detail))

    def _announce(self, outcome: tuple[int | None, dict, tuple[str, str, str, str, int | None, str | None] | None]) -> None:
        board_id, payload, announce = outcome
        if board_id is not None:
            hub.publish(board_topic(board_id), "health", payload)
        if announce is not None:
            event, title, body, level, integration_id, subject = announce
            notify.emit(event, title, body, level=level, integration_id=integration_id, subject=subject)

    def _write(self, check_id: int, ok: bool, latency: int, detail: str) -> tuple[int | None, dict, tuple[str, str, str, str, int | None, str | None] | None]:
        """The database half: everything that must not run on the event loop."""
        settings = get_settings()
        now = utcnow()
        with db_session() as db:
            check = db.scalar(
                select(HealthCheck).options(selectinload(HealthCheck.widget)).where(HealthCheck.id == check_id)
            )
            if check is None:
                return None, {}, None
            was_ok = check.last_ok
            check.last_ok = ok
            check.last_latency_ms = latency
            check.last_checked_at = now
            check.last_error = "" if ok else detail[:300]
            name = (check.widget.title if check.widget else "") or check.target
            # A check on a card of a muted connection is as quiet as the card.
            integration_id = check.widget.integration_id if check.widget else None
            board_id = None
            # In maintenance the check goes on and the tile shows what it finds,
            # but nothing is told and no outage is opened. The bars get no
            # sample either, so they draw the stretch grey instead of red.
            quiet = check.widget is not None and maintenance.covering(
                db, integration_id=integration_id, widget_id=check.widget.id, now=now) is not None
            if check.widget is not None:
                page = db.get(Page, check.widget.page_id)
                board_id = page.board_id if page else None
                if not quiet:
                    history.record(db, check.widget.id, {"latency": float(latency), "up": 1.0 if ok else 0.0})
            announce: tuple[str, str, str, str, int | None, str | None] | None = None
            if ok:
                if check.down_since is not None:
                    open_outage = db.scalar(
                        select(Outage).where(Outage.check_id == check.id, Outage.ended_at.is_(None))
                    )
                    if open_outage is not None:
                        open_outage.ended_at = now
                        if open_outage.announced and not quiet:
                            length = int((now - open_outage.started_at).total_seconds())
                            announce = ("recovery", f"{name} is back", f"{name} answers again after {length // 60} minutes.", "info", integration_id,
                                        dependencies.subject_of(check.widget))
                        if open_outage.announced:
                            chronicle.record("recovery", level="ok", widget_id=check.widget_id, integration_id=integration_id,
                                             name=name, detail=f"{length_of(open_outage, now)} min", db=db)
                check.down_since = None
            else:
                if check.down_since is None:
                    check.down_since = now
                if not quiet:
                    open_outage = db.scalar(
                        select(Outage).where(Outage.check_id == check.id, Outage.ended_at.is_(None))
                    )
                    if open_outage is None:
                        # The first failure, or one that outlasted a maintenance:
                        # the outage counts from here, not from the quiet hour.
                        check.down_since = now
                        db.add(Outage(check_id=check.id, started_at=now))
                    else:
                        down_for = (now - check.down_since).total_seconds()
                        if down_for >= settings.outage_threshold_seconds and not open_outage.announced:
                            open_outage.announced = True
                            announce = ("outage", f"{name} is down", f"{name} has not answered for {int(down_for // 60)} minutes ({detail}).", "error", integration_id,
                                        dependencies.subject_of(check.widget))
                            # Written when it counts as an outage, dated when it began: a blip
                            # shorter than the threshold is no line of the chronicle.
                            chronicle.record("outage", level="bad", widget_id=check.widget_id, integration_id=integration_id,
                                             name=name, detail=detail, at=open_outage.started_at, db=db)
            payload = {
                "check_id": check.id, "widget_id": check.widget_id, "ok": ok, "latency_ms": latency,
                "detail": detail, "down_since": check.down_since.isoformat() if check.down_since else None,
                "changed": was_ok is not None and was_ok != ok,
                # The tile's bars travel with every result; otherwise they only
                # moved when the whole board was loaded again.
                "bars": uptime_bars(db, check.widget.id, bars_window(check.widget.options)) if check.widget is not None else None,
                # What it hangs on that is down, so the tile says why (roadmap M5).
                "cause": dependencies.cause(db, dependencies.subject_of(check.widget) or "") if not ok and check.widget is not None else "",
            }
        return board_id, payload, announce


health = HealthService()


def length_of(outage: Outage, now: datetime) -> int:
    """Whole minutes an outage lasted."""
    return int((now - outage.started_at).total_seconds() // 60)


def check_payload(check: HealthCheck) -> dict:
    return {
        "id": check.id,
        "kind": check.kind,
        "target": check.target,
        "follows_integration": not check.target,
        "interval_seconds": check.interval_seconds,
        "timeout_seconds": check.timeout_seconds,
        "expect_status": check.expect_status,
        "insecure": check.insecure,
        "enabled": check.enabled,
        "last_ok": check.last_ok,
        "last_latency_ms": check.last_latency_ms,
        "last_checked_at": check.last_checked_at.isoformat() if check.last_checked_at else None,
        "last_error": check.last_error,
        "down_since": check.down_since.isoformat() if check.down_since else None,
    }


def widget_target(widget: Widget) -> str:
    return widget.link or ""


def ensure_check_for_widget(db, widget: Widget) -> HealthCheck | None:  # noqa: ANN001
    """App tiles get a check on their link automatically.

    A tile that follows an app and has no link of its own gets a check without
    a target, which follows the app on every round (``service_target``).
    """
    follows_app = widget.kind == "core.app" and bool((widget.options or {}).get("app_id"))
    wants = widget.kind == "core.app" and (bool(widget.link) or follows_app) and widget.options.get("check", True)
    existing = widget.health_check
    if wants and existing is None:
        existing = HealthCheck(widget_id=widget.id, target=widget.link, kind="http",
                               interval_seconds=get_settings().health_interval_seconds)
        db.add(existing)
    elif wants and existing is not None and existing.target != widget.link and existing.kind == "http":
        existing.target = widget.link
    elif not wants and existing is not None and widget.kind == "core.app":
        db.delete(existing)
        return None
    return existing


#: The windows an app tile can show: hours covered and number of bars.
BAR_WINDOWS: dict[str, tuple[int, int]] = {"30d": (720, 30), "7d": (168, 28), "24h": (24, 48), "6h": (6, 48), "1h": (1, 60)}
LIVE_BARS = 48
#: Windows longer than the history keeps (a day of minute averages). They are
#: read from the outages, which are kept a year.
#:
#: ⚠️ Every outage is there, the short ones included: one is opened on the
#: first failed check and closed on the first good one; only announcing it
#: waits for the threshold. What none of them knows is a stretch in which
#: nexdeck itself was not running: nothing was checked, and it counts as up.
LONG_WINDOWS = ("7d", "30d")


def bars_window(options: dict | None) -> str:
    window = str((options or {}).get("bars") or "24h")
    return window if window in BAR_WINDOWS or window == "live" else "24h"


def uptime_bars(db, widget_id: int, window: str = "24h") -> list[float | None]:  # noqa: ANN001
    """Availability as a row of bars: 1.0 up, 0.0 down, None unknown.

    ``24h``, ``6h`` and ``1h`` slice the window evenly; ``live`` takes the
    last checks as they were recorded, one bar each. Raw checks are kept for
    a few hours and then folded into minute averages, so an old "check" in
    the live row is really a minute.
    """
    if window in LONG_WINDOWS:
        return bars_for(db, {widget_id: window}).get(widget_id, [None] * BAR_WINDOWS[window][1])
    hours = 24 if window == "live" else BAR_WINDOWS.get(window, BAR_WINDOWS["24h"])[0]
    return bars_from(history.series(db, widget_id, "up", hours=hours), window)


def bars_for(db, wanted: dict[int, str]) -> dict[int, list[float | None]]:  # noqa: ANN001
    """The bars of many cards at once, ``{widget id: window}`` in.

    ⚠️ One pair of queries per window instead of one pair per card. A board
    with thirty checked cards used to make sixty.
    """
    out: dict[int, list[float | None]] = {}
    by_window: dict[str, list[int]] = {}
    for widget_id, window in wanted.items():
        by_window.setdefault(window, []).append(widget_id)
    for window, widget_ids in by_window.items():
        if window in LONG_WINDOWS:
            out.update(outage_bars_for(db, widget_ids, window))
            continue
        hours = 24 if window == "live" else BAR_WINDOWS.get(window, BAR_WINDOWS["24h"])[0]
        for widget_id, points in history.series_for(db, widget_ids, "up", hours=hours).items():
            out[widget_id] = bars_from(points, window)
    return out


def outage_bars_for(db, widget_ids: list[int], window: str, now: float | None = None) -> dict[int, list[float | None]]:  # noqa: ANN001
    """Bars of a long window from the outages: each the share of its slice that was up.

    A slice before the check was made is unknown, and one it covers only in
    part is measured over that part. An outage still open runs until now.
    Maintenance is taken out the same way: it is neither up nor down, and a
    slice that was all maintenance is unknown, drawn grey.
    """
    hours, bars = BAR_WINDOWS[window]
    end = time.time() if now is None else now
    start = end - hours * 3600
    width = hours * 3600 / bars
    checks = {row.widget_id: row for row in db.execute(
        select(HealthCheck.id, HealthCheck.widget_id, HealthCheck.created_at, Widget.integration_id)
        .join(Widget, Widget.id == HealthCheck.widget_id).where(HealthCheck.widget_id.in_(widget_ids)))}
    quiet = maintenance.spans_by_widget(db, {row.widget_id: row.integration_id for row in checks.values()}, start, end)
    spans: dict[int, list[tuple[float, float]]] = {}
    if checks:
        for check_id, began, ended in db.execute(
            select(Outage.check_id, Outage.started_at, Outage.ended_at).where(
                Outage.check_id.in_([row.id for row in checks.values()]),
                (Outage.ended_at.is_(None)) | (Outage.ended_at >= datetime.fromtimestamp(start, UTC)),
            )
        ):
            spans.setdefault(check_id, []).append((began.timestamp(), ended.timestamp() if ended else end))
    out: dict[int, list[float | None]] = {}
    for widget_id in widget_ids:
        check = checks.get(widget_id)
        if check is None:
            out[widget_id] = [None] * bars
            continue
        since = check.created_at.timestamp() if check.created_at else end
        row: list[float | None] = []
        for index in range(bars):
            left = max(start + index * width, since)
            right = start + (index + 1) * width
            away = maintenance.overlap(quiet.get(widget_id, []), left, right)
            measured = right - left - away
            if measured < 1:
                row.append(None)
                continue
            down = 0.0
            for began, until in spans.get(check.id, []):
                inside = max(0.0, min(right, until) - max(left, began))
                if inside:
                    # Down during maintenance is not down.
                    inside -= maintenance.overlap(quiet.get(widget_id, []), max(left, began), min(right, until))
                down += inside
            row.append(round(max(0.0, 1 - down / measured), 4))
        out[widget_id] = row
    return out


def bars_from(points: list[tuple[int, float]], window: str) -> list[float | None]:
    """The shape of the row, once the numbers are in hand."""
    if window == "live":
        values: list[float | None] = [round(value, 2) for _ts, value in points[-LIVE_BARS:]]
        return [None] * (LIVE_BARS - len(values)) + values
    hours, bars = BAR_WINDOWS.get(window, BAR_WINDOWS["24h"])
    if not points:
        return [None] * bars
    now = int(time.time())
    slice_seconds = hours * 3600 / bars
    buckets: list[list[float]] = [[] for _ in range(bars)]
    for ts, value in points:
        index = min(bars - 1, int((ts - (now - hours * 3600)) / slice_seconds))
        if 0 <= index < bars:
            buckets[index].append(value)
    return [round(sum(b) / len(b), 2) if b else None for b in buckets]


def is_datetime(value) -> bool:  # noqa: ANN001
    return isinstance(value, datetime)
