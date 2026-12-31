# Changelog

All notable changes to nexdeck. The format follows Keep a Changelog; the
project uses semantic versioning.

## 1.15.2 (2026-12-31)

### Security

- **A member can no longer point nexdeck at the server it runs on.** The addresses a member types in, for a notification channel, a health check or an RSS card, may not lead to loopback or to the metadata service of a cloud. Only the usual spelling was recognised: `127.1`, `2130706433`, `0x7f000001`, `0.0.0.0` and others reached the same places, directly or through a redirect, and the metadata address in such a spelling was not refused for connections either. Every spelling of an address is now read as the address it is; names are, as before, not looked up. Using it took an account on the installation. Connections an administrator sets up may still use loopback, and `NEXDECK_ALLOW_LOOPBACK_TARGETS=1` still lifts the rule for members. Thanks to Ugur Celik (ucsurf) for the private report.
- **Build tools: glob 15.0.20 and minimatch 11.0.31.** The versions before had several advisories, among them GHSA-w4g8-mp59-hhc3 and GHSA-p9q2-3w37-w9wr. Both only run while the frontend is built and are not in the image.

## 1.15.1 (2026-12-28)

### Fixed

- **Pocket ID 3.** Pocket ID 3 moved its user list and its audit log to new addresses, so both cards and the connection test failed after the upgrade. nexdeck asks for the new ones first and falls back to those of Pocket ID 2, so both versions work, and it notices when Pocket ID is upgraded while nexdeck keeps running. A key that lacks a permission is now told which one: Users needs `users:read`, Recent sign-ins `audit-logs:read` (#92).

## 1.15.0 (2026-12-22)

### Added

- **Dawarich in kilometres or miles.** Both Dawarich cards have a Unit option: as in Dawarich, km or mi. Dawarich's API answers in kilometres whatever its own setting says, so the cards showed kilometres to everyone; they now read the unit of the account and convert. An account set to miles therefore shows miles after the update without touching a card. The history of the distance is kept apart for each unit, so a chart never joins kilometres and miles into one line and starts anew in miles (#89).

### Security

- **Test tool: parse5 8.1.1.** parse5 8.0.1 could be made to hang by malformed text (GHSA-wp8c-jm64-5g84). It only runs in nexdeck's own tests and is not in the image.

## 1.14.0 (2026-12-17)

### Added

- **Silo.** What is playing on a Silo server, with every user's streams and their posters, how many movies, series and items its library holds, and its libraries with a scan of one or of all. Needs an administrator's API key and Silo's own address, not its Jellyfin port. A beta, built from Silo's API before its 1.0 (#88).

### Security

- **Build tools: Vite 7.3.8 and semver 6.3.2.** Vite 7.3.7 let a development server exposed to the network run code (GHSA-p4f5-76q4-ffq7), and semver 6.3.1 had a regular-expression denial of service in range parsing (GHSA-rfgr-cjwv-66j6). Both only run while the frontend is built and are not in the image.

## 1.13.0 (2026-12-09)

### Added

- **wger in kilograms or pounds.** Both wger cards have a Unit option: as in wger, kg or lb. A card set to the other unit than wger's converts every weight and change, so the weight can read in pounds while wger keeps kilograms, or the other way round (#87).

### Fixed

- **wger shows pounds as pounds right after switching.** nexdeck kept wger's unit for an hour but the weigh-ins for a minute, so right after switching wger to lb the card showed pound values labelled kg. The unit is now read as often as the weigh-ins. The history of the weight is kept apart for each unit, so a chart never joins kilograms and pounds into one line (#87).

### Security

- **React Router 7.18.7.** React Router 7.18.3 had three advisories for server-side rendering: an unbounded route-manifest expansion (GHSA-2rq8-3rm6-2w8f), an escaping gap in meta refresh attributes (GHSA-mjj8-rxh9-q8f5) and prototype pollution in its turbo-stream deserializer (GHSA-qhgm-jj2j-75wj). nexdeck renders in the browser only, so none of them could be reached; the fixed version is in anyway.
- **Build tools: cross-spawn 7.1.2 and glob 14.0.7.** Both only run while the frontend is built and are not in the image (GHSA-ghv9-86vm-4v8m, GHSA-qxr8-q827-836c).
- **DOMPurify 3.5.1.** DOMPurify 3.4.17 could let template expressions reassemble in sanitized output when the SAFE_FOR_TEMPLATES option is on (GHSA-qm7q-q8h9-jg8q, GHSA-hrxw-jjj6-2g2j). nexdeck does not use that option, so it could not be reached; the fixed version is in anyway.
- **Build tool: terser 5.51.4.** It only runs while the frontend is built and is not in the image (GHSA-6jpm-p5cq-9q44).

## 1.12.0 (2026-11-27)

### Added

- **Home Assistant: several entities as one number.** A new card adds up, averages or takes the lowest or highest of several entities, or counts how many of them there are or how many are on or open: the power of six plugs, the mean of four thermostats, the windows left open. A group stands for the entities in it. An entity that is unavailable is left out and the card says how many it counted (#82).
- **Home Assistant: a history chart.** A new card draws up to eight entities as lines over the last hour, six hours, day or week, read from Home Assistant's own history, so it is full the moment it is placed. A name after a `|` labels a line (#82).
- **Decimals for a Home Assistant entity.** The Entity card has a Decimals field. Empty keeps the usual way; a number shows that many, so a rate of 0.07 per kWh no longer reads 0.1 (#78).
- **Prometheus: several queries on one chart.** A new card, Several queries, draws up to six PromQL queries as curves on one chart, one per line as label | query | colour | unit. It reads Prometheus' own history for the last 30 minutes, 6 hours or 24 hours, so the chart is full the moment the card appears instead of filling up while it is open. The first curve's latest value is the big number above it, "CPU 42 %" with the other curves under it, and its warning and alarm thresholds are drawn as dashed lines. A query that returns several series draws one curve for each, named by the labels in which they differ; a query that fails is named under the chart with Prometheus' reason while the others still draw. Pointing at a history card now shows every line's value at that moment, here and on the speed test histories (#81).
- **Bambuddy, in beta.** Four cards for the Bambu Lab printers that Bambuddy manages, read with an API key that may read status: Printer shows whether a printer is idle, printing, paused or failed, its job with progress, time left and layer, the nozzle and bed temperatures and its last print, red or yellow with the printer's own HMS message; AMS shows each slot with its filament, colour and what is left on the spool, yellow below a line you set; Printers lists every printer with its state and progress; Print queue shows what waits and what prints now. A card with one printer lets you pick it. Only reading: nothing on the cards starts, pauses or stops a print (#80).

### Fixed

- **The JSON API card keeps the decimals it is set to.** Every number below 10 showed one decimal and every other none, whatever the card's Decimals said. A card set to 2 now shows 0.07, one set to 1 shows 23.4 instead of 23 (#78).
- **MCP clients that ask for a newer protocol version connect.** A client that sent the MCP-Protocol-Version header already on its first message, with a version nexdeck does not speak (the Python SDK 2.x does), was turned away with 400 before the version could be agreed. Now the first message agrees on a version nexdeck speaks, and the header is checked on the messages after it (#79).

### Security

- **i18next 26.7.2.** i18next 25 could be made to change JavaScript's own built-in objects through a crafted translation resource (GHSA-6jcc-5g8w-32mx). nexdeck only loads its own translations, so nothing from outside could reach it; the fixed version is in anyway.

## 1.11.0 (2026-11-22)

### Added

- **nexnotes, in beta.** Two cards for the notes app of the nexapps family, read with an API token: Pinned notes shows the pinned notes with their first line and how far their checklists are, each opening in nexnotes; A note or checklist shows one note with its open items first, "3 of 8" and "+n more", or its first lines. With a token that may write, a tap ticks an item off right on the card, also on a wall tablet. Both cards ask every 30 seconds and draw anew only when the note changed. While nexnotes cannot be reached, they keep the last state with an orange line saying since when, and nothing can be ticked until it answers again. A note that was deleted, locked or is no longer shared is said on the card without anything of what it showed.

## 1.10.0 (2026-11-21)

### Changed

- **A new mark.** nexdeck's logo is now three stacked cards with a chart, in cyan, on a white tile in light mode and a dark one in dark mode. The favicon follows the system, and the icons of the installed app, the notification badge and the pictures in the README are new. A logo of your own under Appearance still takes its place.
- **The nexapps logos are new too.** The logos nexdeck brings along for the apps of the nexapps family, for tiles and containers, are their new marks.

### Fixed

- **An installed app shows the new mark.** The icons and the favicon came without a cache header, so a browser kept them as long as it liked and could install the web app with an old icon. They are now asked for again before use, and their addresses carry a version that passes old copies by.

## 1.9.3 (2026-11-20)

### Fixed

- **TrueNAS 24.10 over https connects.** 1.9.1 taught nexdeck that TrueNAS 24.10's redirect to its login page means "no current API", but the WebSocket client followed that redirect on its own, could not follow it to an `https://` address and gave up, so the card said TrueNAS could not be reached. The client no longer follows redirects, the redirect reaches the check made for it, and 24.10 is read over its REST API (#75).

## 1.9.2 (2026-11-19)

### Fixed

- **The SMB sessions card is grey on TrueNAS 25.10, not red.** TrueNAS 25.10 keeps the sessions to itself, which is no fault of the NAS, yet the card showed it as a failure and stood among the cards that need attention. It now says so in grey, and the sessions show from TrueNAS 26 on (#76).
- **Adding a card asks where you can see it.** With two connections of a kind, a click on a card asks which one to use, and that question, like any refusal, stood at the top of the card library. Whoever had scrolled down to the card saw nothing happen. Both are now brought into sight (#76).

## 1.9.1 (2026-11-19)

### Fixed

- **TrueNAS 24.10 is recognised again.** TrueNAS before 25.04 has no `/api/current`, and 24.10 does not answer it with 404 but sends it to its login page. nexdeck took that for a newer TrueNAS behind a proxy and refused to read it. A redirect to TrueNAS' web interface now counts as the 404 it stands for, so 24.10 is read over its REST API as before, with the system, pools and alerts cards (#75).

## 1.9.0 (2026-11-19)

### Added

- **TrueNAS: open SMB sessions.** The Services card shows how many SMB sessions are open while SMB runs, so you see whether anybody is connected; it can be switched off like any other part of a card. TrueNAS 25.04 and 26 or later tell the count to a Read-Only Administrator. TrueNAS 25.10 keeps it to itself (the method is private there and would write a warning into its log on every call), so on 25.10 the card shows the services as before (#73).
- **TrueNAS: who is connected over SMB.** A new card, SMB sessions, lists each user with the machine they are on and how long they have been connected, so you know whom a restart would cut off. A Mac's several sessions to the NAS are one row. Like the count, it needs TrueNAS 25.04, or 26 or later; on 25.10 the card says why it stays empty (#73).

### Fixed

- **Arcane 3.** Arcane 3.0 moved every route of its API from `/environments` to `/agents` and names the action of a button in the query, so with Arcane 3 every Arcane card stayed empty and the connection test failed. nexdeck now asks for `/agents` first and falls back to `/environments`, so Arcane 2 and 3 both work, and it notices when Arcane is upgraded while nexdeck runs. On Arcane 3 the Update button of a container needs the permission `image-updates:apply` (#74).
- **nexpaper: follow-ups have their name.** nexpaper 1.5.0 sends a day to look at a document again among the deadlines; the Deadlines card showed it as `follow_up` and now says Follow up.

### Security

- **The dependency audit accepts a second advisory, until 31 December 2026.** GHSA-fc5q-39xc-vjpf (picomatch backtracks without end on a crafted glob such as `+(*)`) is reached only by the tools that build and test the interface, which match nexdeck's own globs; nothing of it is in the image, and no fixed version exists yet. Like the first, the entry names its package and ends on its day.

## 1.8.0 (2026-11-11)

### Added

- **Piwigo.** How many photos and albums a gallery holds, how many photos each album has, and its users with the day each came last. Users, tags and comments need the API key of an administrator (Piwigo 16.1 or newer); without one the albums a key may see are counted. A beta (#69).

### Changed

- **nextasks is out of beta.** Its maintainer released it after it had run on nextasks.

### Fixed

- **A port typed into its own field is a port again.** NUT, IMAP and Minecraft turned it down with "That is not a port number", because a number field is kept as `3493.0`; only an empty field or a port in the address worked (#70).
- **NUT shows watts for a UPS that sends a power of 0.** Network cards that do not measure power, such as the APC AP9630, still send `ups.realpower` as 0. When the UPS carries a load, the watts are now worked out from its rated watts and the load, as for a UPS that sends no power at all (#71).

## 1.7.0 (2026-11-09)

### Added

- **Calculate on the JSON API cards.** The Value and the List card take an optional formula over what they read, so a temperature in °C shows in °F with `value * 9 / 5 + 32`, and kilobytes as megabytes with `value / 1024`. It is the small calculation language of the custom cards: numbers, `+ - * /`, brackets, `round`, `abs`, `min` and `max`, and `{field}` for another field of the same response or entry; nothing else is run. Thresholds, decimals and the history read the result, and each badge of a Value card may carry a formula of its own as a fourth column. Without a formula a card reads as before (#67).

### Fixed

- **BookOrbit 3.** From BookOrbit 3.0 the reading and recently added shelves come wrapped in an object with the size of the shelf; the connection test stayed green while every shelf card turned red with "not the way BookOrbit does". Both shapes are read now, and on BookOrbit 3 the Library card counts every book being read, past the fifty a shelf hands out (#68).

## 1.6.0 (2026-11-09)

### Added

- **Synology with two-factor sign-in.** A Synology connection whose account signs in with a second factor no longer fails: once it is saved, an admin enters the six-digit code from the authenticator app or Synology Secure SignIn, and DSM keeps nexdeck as a trusted device, so no code is asked again. The code is never stored, the device credential is kept encrypted, never shown and never exported, and it is dropped when the address, the user or the password change; the device can be removed again from the same place. Checked on DSM 6.2, not yet on DSM 7 (#66, contributed by iamevl).

### Fixed

- **The chart over a day has a popup too, and its lines keep off the legend.** Pointing at the short chart of a chart card names the time and every line's value, as the 7 d, 30 d and 1 y ranges already do. In a small card the lines ran over the legend below them and drew across its names; they now fill the space they are given (#65).

## 1.5.1 (2026-11-09)

### Fixed

- **Every line in the chart popup.** On a chart card with more than one line, the popup of the 7 d, 30 d and 1 y ranges named only the first line. It now names every line at the moment under the pointer, with its colour, name and value, and each line gets its own dot; a line with no value at that moment stays out of the popup (#65).

## 1.5.0 (2026-11-07)

### Added

- **nextasks, in beta.** Four cards for the tasks of a family or a small group: Today in nextasks counts what is overdue, due today and due in the next 7 days (red with anything overdue, yellow from five due today); Due tasks lists them, overdue first, each opening in nextasks; Assigned to me counts the open tasks of the token's account and lists the first; Task list shows the open tasks of one list, such as the shopping list. A read token is enough, days are counted in the account's time zone, and spaces the account has hidden stay off the cards. Notes, attachments and tags never reach a card.

## 1.4.0 (2026-11-06)

### Added

- **Speed tests from UniFi.** Two new UniFi cards read back the speed tests the gateway runs itself, on its schedule or by hand, so no second container is needed for it: Speed test shows download, upload, latency and how long ago, and Speed test history draws them over a day, a week, a month or three, as a line or as bars. On a gateway with more than one internet line each line is drawn apart, and a card can keep to one of them. Works with the API key and with a local account (#64).
- **Wrap long text on JSON API cards.** Both JSON API cards have a switch that breaks a long text onto further lines instead of ending it in "…": the value of the Value card, and the titles, subtitles and values of the List card. Off by default, so cards already on a board look as before (#63).

### Security

- oauthlib 4.0.1, for an advisory on the device flow (GHSA-3jp2-3mrg-2vxc), which apprise never uses.

## 1.3.0 (2026-11-05)

### Added

- **Maintenance every week.** For backups, updates and restarts that come back, the maintenance dialog of a card plans a window on chosen days, from a time, for one to 24 hours. Shortly before each start nexdeck puts the connection or the app tile into maintenance by itself, so nothing about it is told, no outage is opened and the availability bars draw the time grey, just as with maintenance set by hand. "End now" ends this week's window and leaves the plan. The time is the clock of the browser it was set in, and stays the same across summer time. `POST /api/v1/maintenance/plans`.

### Fixed

- **A stopped game server is red on its row.** The Servers cards of Pterodactyl and Calagopus showed a server that is offline with a green dot. It is red now and stays at the end of the list, and as before it leaves the colour of the card alone, since a server switched off on purpose is nothing to alarm about.

## 1.2.0 (2026-11-02)

### Added

- **Maltrail.** What its sensors found on the network today, how many of the events are serious and when the last one came, the newest findings with where they came from, and the events of the last days. It signs in like Maltrail's own page, with the old digest of every release and the PBKDF2 proof of the code after 3.5 (#61).
- **Calagopus.** The game servers of an account: how many run, each one with its state, memory and processor use, and buttons to start and stop it, the same cards as Pterodactyl.
- **Dutch, Polish, Brazilian Portuguese, Russian, Ukrainian, Japanese and Simplified Chinese.** The whole interface, the card editor, the skins, the assistant and what the services report, in seven more languages. Polish, Russian and Ukrainian count in all their plural forms. A word that reads wrong is worth an issue.

### Changed

- **TrueNAS System draws the history of its memory.** In the rows view the Memory row shows a line of the last readings, as Docker load does, instead of an empty bar. CPU stays a bar coloured at 75 and 90 per cent.
- **A smaller first load.** The phrases with numbers of each language arrive with that language instead of all of them with the page, about 13 kB less to load.

### Fixed

- The two languages of the top bar under Profile and the role of a user under Users had no room for longer names, such as "Português (Brasil)" or "Администратор".
- **A backup that ended in a warning turns its card yellow.** The cards of Zerobyte and Backrest, and Kopia's for a snapshot with errors, showed the warning in the row and stayed green themselves, and the summary cards now count these runs. As with every card, the colour shows with Show findings on.

### Security

- pyasn1 0.6.5, for four advisories about the time it takes to decode crafted data.

## 1.1.1 (2026-10-30)

### Changed

- **Skins from the Card shop are found in the skin workshop**, with a search of their own, and no longer among the cards and connections of the Card shop under Custom cards.
- **The default skin.** The skin workshop speaks of it plainly: "Make default" instead of "Wear for everybody", and each skin says whether it is the default or your skin. nexdeck without any skin is a row of its own there, so the default can be set back to none from the workshop as well as from Look.

### Added

- **No skin for one account.** Under Profile an account can wear nexdeck as it is, without the default skin and without 1984, whatever everybody else wears.

### Fixed

- The field to bring in a skin said its help twice, and the skin workshop still pointed to a page called Appearance.

### Security

- **A picture of a custom card no longer makes a service act.** A picture path the card writes itself goes through the same check as a read of its kind, when the card is checked, before nexdeck signs it and again when it is fetched, so a path such as `/relay/0?turn=off` is refused instead of being asked with the connection's credentials every time a board is opened. The Card shop shows the picture paths of a card when it is installed, and an update that brings new ones is a change you confirm.
- **GETs that act are not reads.** Watchtower's `/v1/update`, ntfy's publishing, cup's and the m3u editor's refresh, changedetection's recheck, the pings of Healthchecks and Uptime Kuma, n8n's webhooks, Elasticsearch's refresh and flush and GoatCounter's count are refused for custom cards, and a card asking one is refused when it is checked.
- **The card help asks on its own only what is known to read.** It asks the paths you named and those nexdeck's own cards read from the kind; a path the AI chose beyond those is not asked before you take the card over, the AI is pointed at the known paths once, and the proposal says which paths were left unasked. The chat asks only known paths of a kind.
- **Copying a custom card** to another board is checked like placing it: a card that was not released to members stays an administrator's to place.

## 1.1.0 (2026-10-30)

### Added

- **Skins.** A skin redraws more than the colours of nexdeck, in three layers: colours, corners and type; building blocks that are only data (little pixel pictures drawn as rows of characters, frames cut from them, a tile for the desk, decorations at the corners of a part, symbols of their own for ok, warning and fault, motions from a fixed list and short synth sounds); and a style sheet of its own. That style sheet names parts of nexdeck such as `card`, `card-titlebar` or `button`, never its classes, and nexdeck writes it anew from what it allows: nothing in a skin fetches from anywhere, covers a dialog or hides a button, and symbols for a fault have to differ in shape, not only in colour. An administrator brings skins in under System, Skin workshop (a look or a theme comes in as a skin of colours) and chooses the one everybody wears there or under System, Look, where each setting a skin replaces says so; every account can wear another one for itself under Profile, with its sounds switched on if it likes. Pages that ask for a password, a key or a confirmation always keep nexdeck's own drawing, with the skin's colours.
- **1984 is a skin.** It looks exactly as before and keeps its four choices; a look saved before still means 1984.
- **The skin editor.** Under System, Skin workshop an administrator builds a skin by clicking: start from nothing, a copy, one of the looks or the example of a game console, and see every change at once on a stage of real cards, bars, buttons and a dialog, dark or light, as wide as a phone, a tablet or a screen. Click a part on the stage to give it a frame, a motion, a sound or a decoration; draw sprites pixel by pixel or bring in a small picture; take colours from a theme or set them one by one, with the ones that read badly marked. The skin's own style sheet waits behind Advanced. What is wrong is said with its line, undo goes back a step at a time, and a skin not yet saved is kept in the browser.
- **Skins made by the assistant.** With the assistant set up, the editor's tab AI makes or changes a skin from a sentence such as "like a game console of the nineties". The assistant then looks at the stage once, in dark and in light mode, and improves what reads badly or does not fit yet: Claude is shown a picture of each, other models what the stage found in words. It says in a sentence what it made or changed. Sections you lock stay exactly as they are, and each answer is one step back. Only the sentence, the skin and pictures of the stage with invented data leave. The log notes how many tokens each request took.
- **Models that see pictures.** Under System, Assistant a model of the OpenAI form (Ollama, LM Studio) can be marked as one that understands pictures, so the skin editor shows it the stage too.
- **Skins in the Card shop.** Skins sit in the Card shop beside cards and connections, with a filter of their own and pictures of the editor's stage, dark and light. A skin is installed with one click under its own name, or the next free one, and every installation compiles it itself, so a skin from the shop reaches no page a skin may not reach and fetches nothing. A newer version is offered in the skin workshop and in the shop, and what you changed here can be kept as a copy. In the skin workshop each skin of your own can be shared in the Card shop.

### Changed

- **One place to choose the look.** System, Look starts with the skin everybody wears; 1984 is chosen there among the skins, with its four choices, and is no longer one of the card styles. The list of looks is gone: each look is a starting point for a skin. Choosing a skin shows its colours on the page at once, and leaving the page puts your own look back without reloading.

## 1.0.2 (2026-10-30)

### Fixed

- **mailcow: the right side of the domain and mailbox cards** (#57). A domain shows its mailboxes against the limit (1 / 5), and a mailbox the space it uses in words (10.5 GB) instead of the bytes themselves.
- **FortiGate: a dial-up tunnel no longer counts as down** (#58). FortiOS 7.6 lists the template of a dial-up tunnel with an empty type and no selector, and names it in its clients as their parent; that template is left out like the dial-up templates before, so the card shows the connected clients and counts only real tunnels.

### Security

- **The card help sends values only for what you agreed to.** Sample values go to the provider for the one request the tick or the permission in the chat names. The answers nexdeck reads to check a proposal, of another path or of another connection, go only as their shape, and the proposal says when nexdeck asked a connection other than the one chosen. Every question the card help puts to a service is in the chronicle, and a chat draft that cannot read a service tells the provider only a code, never the name of the connection.
- **Fewer things slip through the filters.** With the tick, values under a credential name in any spelling (X-Api-Key, privateKey, accessKey, pwd), MAC addresses, host names in text and key-like strings are held back; keys that name a machine (nas01, pve-node2) count as data. Demo data that are shared are checked by the same list of credential names, in nexdeck and in the Workshop.
- **A link from a template stays at the service.** It leads underneath the address of the connection, or to an address written out whole without blanks in it; a card that leads elsewhere with values in the link is refused when it is checked.
- **A deeply nested style sheet of the look is refused** with a message instead of an error of the server.

## 1.0.1 (2026-10-29)

### Fixed

- **The card help no longer guesses.** Asked for a card, the AI is shown the paths nexdeck's own cards read from that kind of service, and nexdeck asks every path of its proposal of a connection of that kind before it is shown. A path the service does not answer goes back to the AI once with the paths that work, and an answer the AI chose without seeing it goes back once with its shape (field names and types, values only with the tick), so the card reads fields the service really has. Asked for a card about missing episodes in nexcrate, it had taken Sonarr's address and counted fields that were not there. The chat's drafts are checked the same way.
- **The preview beside a proposal of the card help is drawn.** It needs example answers, which the AI leaves out; they are now made from the service's answers and made up the way a card's demo data is, so nothing real goes into them. Before, the editor's preview of a proposal could never be drawn.
- **Formulas and names only you know.** The AI is told how a formula refers to the answer (in braces) and leaves a name only the administrator knows, such as a status page, open in the path instead of inventing one.
- **Years are written as years.** A whole number in a field named for a year (year, productionYear, release_year) shows as 2005, not 2,005, on every custom card.
- **The step Data offers only paths a card can read.** Paths that the built-in cards ask only with a window of dates (nexcrate's calendar answered 422 without one) and Prometheus text are no longer offered.
- **Readable in every language.** The hint under a failure of a custom card is translated, the selection in the YAML editors is readable in the dark theme, and the note under a proposal says that the tick for sample values is used up with the request it went with.

### Security

- **The style sheet of the look is read the way a browser reads it.** The check for the administrator's own CSS looked at the text, so `\75 rl(https://…)`, which a browser reads as `url(`, and `image-set("https://…")` or `src("https://…")` went through and could have fetched from a foreign address for everyone who opens a board. The sheet is now taken apart into tokens with CSS escapes decoded, and every address in it, in `url()`, `src()`, the image functions and `@import`, has to be a `data:` address written out, not one handed over by `var()`, `env()` or `attr()`. Sheets that fetch nothing are kept as they were.

## 1.0.0 (2026-10-29)

The first stable version. nexdeck now takes cards of your own, built without code, and shares them in the Card shop.

### Added

- **Custom cards.** An administrator builds a card of their own out of the answers of a service: pick a connection, ask it once, click the values you want in the tree of the answer, and the card shows them as a number, a few numbers, a list or a wall of pictures, with the same look, colours and rules as the built-in cards. Values can be filtered, sorted, counted, added up and formatted, and a rule colours a card or a row. Nothing in a card is code: a card is a definition that nexdeck checks, with a small closed language for sums and conditions. Everything lives under System, Custom cards, with the tabs Cards, Integrations, Card shop and My submissions. A card is placed like any other through Add widget, and it reaches users and guests only on a board that is shared with them. At most 200 custom cards.
- **The card editor.** Steps from the source to the finished card, a probe that shows the real answer of the service as a tree, a preview with live data and with made-up data, and a YAML view that shows the same definition: a change on either side shows on the other, and whatever the editor cannot show stays in the YAML. Names and texts can carry five languages.
- **Free cards from twelve blocks.** Rows, columns and dividers, text, values, badges, symbols and pictures, bars, sparklines and lists, and buttons, in four groups, arranged freely when none of the ready forms fits.
- **Buttons on custom cards.** A card or each row of its list can carry buttons that act on the service, with blanks the user fills in, and and a button asks before it runs when it says so; a dangerous one is red and asks twice. Reading never acts: a request that would restart, delete or pause something is refused.
- **Integrations of your own.** For an app nexdeck does not know, an administrator describes the connection: the address, the fields of the form, and how it signs in, with no sign-in, a key in a header or in the address, a user and password, or a session (sign in, keep the ticket, sign in again before it runs out or when the service turns it down). A connection test says what came back. An integration of your own can also say whether the service is up, read its version, show as an app tile and bring card templates of its own.
- **Export and import.** A custom card or integration goes out as a file and comes back in on another nexdeck, and a board export carries the custom cards on it, so a board moves with everything it needs. A board file in `data/boards` brings its custom cards and integrations along.
- **The Card shop.** Off until an administrator switches it on. It lists the cards and integrations others have shared in the [nexdeck Workshop](https://github.com/DerKezorm/nexdeck-workshop), by category, with pictures and thumbs, shows a card with your own data before you take it, says which connection and which rights it needs, and installs it. An installed card gets updates, with what changed in its rights, and a card that was removed from the shop keeps running and says so. With a GitHub sign-in you put your thumb on an entry.
- **Share in the Card shop.** An administrator shares a card or integration straight from nexdeck, signed in to GitHub under their own name. It goes in as an issue in the Workshop, where GitHub Actions check it, render its picture and add it to the catalog; My submissions follows it. Demo data with something that looks like a key are refused, and nothing of the connections goes along.
- **Start from an example.** A new card or integration can start from one of the examples of the Card shop, opened as a draft of your own: Server at a glance (Proxmox), Next episodes (Sonarr), Missing movies (Radarr), Recently added (Jellyfin), Active downloads (qBittorrent), Library (Immich), and integrations for Wallabag, Shiori and NocoDB.
- **AI in the editor.** With an AI set up for the instance, the editor drafts a card from one sentence, changes it on request and translates its texts, and "Ask nexdeck" makes a draft from the chat. The AI only ever writes a definition, which is checked like any other; it never sees the keys of a connection.

### Security

- A custom card asks only the address of its connection, only with GET, follows no redirect, reads at most 2 MB, and every key, password or ticket of the connection is removed from what it gets before anything else sees it. A link built from a template keeps its scheme and host fixed.

## 0.52.0 (2026-10-29)

### Added

- **Your boards for MCP programs.** nexdeck speaks the Model Context Protocol at `/api/mcp`, so Claude Code, claude.ai or another MCP program can read what needs a look, find cards, read a card, the chronicle and the history of a number, and press the buttons cards offer. Off until an administrator switches it on under System, AI from outside (MCP), where the highest level, connectors and tools blocked for everybody are set too, and every key of every account can be revoked. See [docs/mcp.md](docs/mcp.md).
- **Keys per account.** Under My settings, AI from outside (MCP), every account that is not a guest makes keys of its own: a name, the level Read or Read and act, an end after 30, 90 or 365 days or none, and all boards the account may see or only some. A key acts as its account and never sees more; a card it may not see answers like one that does not exist. The key is shown once, with a line for Claude Code and one as JSON; nexdeck keeps only its hash. At most 20 keys and connectors per account. A new password, a disabled account, a guest role or a second factor still owed stops them, and the log masks every key.
- **Rights per tool.** Each key sets Allow, Ask me first or Deny for every tool. Reading is allowed out of the box, pressing asks, and the administrators' tools (diagnosis, container logs) are denied until a key of an administrator allows them. Reading tools are never asked for. A denied or blocked tool is missing from the list and answers like one that does not exist.
- **Presses wait for your answer.** A press that asks, and every dangerous button even where pressing is allowed, becomes a request in the bell, with Allow and Decline, and a page of its own with card, board, row, button, parameters and what it would hit; a channel can bring it as a message ("A program asks to press a button"). A dangerous button needs a second yes. Allow runs exactly what was asked, with the rights as they stand at that moment. A request runs out after ten minutes, and the program learns what came of it with `request_status`. Every press is in the action log and the chronicle with the key's name and who allowed it.
- **Connectors over OAuth.** With connectors allowed, a program needs only the address: it registers itself, the account signs in on a consent page, picks level and boards, and the program gets a key of its own in the same list. PKCE with S256, access tokens for an hour, refresh tokens for 30 days that change with every refresh and end the whole connector when a used one comes back, return addresses only over HTTPS or to the own machine, and registration limited per sender.
- **Wiki.js: recent comments** (#52). A new card lists the newest comments with their page, who wrote them, how long ago and the start of the text, and each row opens the discussion on its page. Wiki.js has no list of all comments, only the comments of one page, so the card asks the pages in rounds: the 50 pages changed last every round and the others in turn, at most 100 pages in two requests every five minutes, and it keeps what it has read. On a wiki with more pages a new comment on an older page shows up within a few rounds, and the card says so until every page has been read once. The API key needs the right to read comments. Run against Wiki.js 2.5.317.

### Changed

- **The bell counts on every page.** Only the live stream of a board brought new notices, so on the settings, System and every other page without a board the number stood still. Such a page now keeps a stream of its own for the bell, and the notices are read once whenever a stream connects, so a reload no longer shows 0 until the bell is opened.
- **Cards of one connection share a request that is on its way.** When several cards ask a service for the same address at the same time, nexdeck sends it once and hands the answer to all of them. Before, only an answer that had already come back was shared, so a slow or hanging service got the most requests: three Proxmox cards on a service that did not answer sent three requests every round. A card that is changed while it waits stops waiting without taking the answer from the others.

### Fixed

- **The foot of the bell on a narrow drawer and a phone.** Longer labels, such as the German ones, broke inside their buttons or did not fit them; now the row of buttons wraps and each label stays on one line.
- **The chronicle showed the card lines of another board.** When a connection is used on two boards and an account may open only one of them, the chronicle also listed the lines about the cards of the other board, because those lines carry the connection too. A line about a card now reaches an account only through the card's own board.
- **A card no longer shows an answer older than it asked for.** Two cards that read the same address with different freshness shared one kept answer for the longer of the two times. The Proxmox guest cards showed the same figures for a minute after the inventory (System, Inventory) had read the guest list, which it does about once an hour, although they ask every thirty seconds.
- **Calendar entries are on your own day** (#56). The calendar cards listed an episode by its day in UTC, so a show at 7 PM in Chicago, already past midnight in UTC, stood under the next day. Entries with a time of day (Sonarr episodes, Sportarr events, iCal appointments written in a time zone) now carry their moment, and the card puts them on the day and clock of the browser that shows it, in the list and in the week and month. Release dates and all-day entries keep their day. Sonarr, Radarr, Lidarr and Readarr are asked for a day more on either side, so an evening show is no longer missing from today once UTC has passed midnight, and the list leaves out days that are already over where you are.
- **The Speedtest Tracker history shows the latest measurements** (#54). The card asked for further pages of results with `page`, which Speedtest Tracker ignores: it pages with `page[number]` and answered every request with page 1, the oldest measurements. On a tracker with more than one page of results the history said "No measurement in this period" although the newest tests were there. Both are sent now, so versions that read `page` keep working.
- **Why a version is not known, in your language.** Under System, Integrations, the hint over a version that could not be read (the service does not name it, did not answer in time, or sent an answer that could not be read) stood in English whatever the language of the page.
- **An updated service shows as current within the hour.** The version a service runs was kept for six hours, so after an update the card went on saying a newer release was out, next to the new version it already ran. A service behind the newest release is now asked again after half an hour, until it runs the newest; one that is current is still asked once per six hours, and so is GitHub.
- **A device is no longer proposed in a container named after it.** The inventory proposed a FRITZ!Box in a container whose name began with "fritz", though it was a recorder that only talks to the box. Connections to devices of their own (FRITZ!Box, routers and firewalls, NAS systems, hypervisors, smart plugs, inverters, cameras, SNMP) are never proposed in a container. For any other service, a container that shares only part of its name is proposed only when its image names the same software.

## 0.51.0 (2026-10-28)

### Added

- **39 new integrations**, all beta, and three new cards for GitHub: a repository, pull requests with the state of their checks, and milestones. Hosts, containers and backups: **Zerobyte** (every backup schedule with source, destination and next run, a button that runs it now, yellow when the last good backup is older than a limit you set), **NUT** (a UPS read from upsd itself, red while it runs on battery), **Garage**, **InfluxDB** (state, buckets and one Flux or SQL query as a number with history, for versions 2 and 3), **ProxMenux**, **Pterodactyl** and **AMP** (servers with state and use, start and stop), **dashdot**, **llama.cpp**, **ArchiveTeam Warrior**, **GoatCounter**, **Umami**, **Jenkins** (jobs with their last build, and a button that builds one), **Woodpecker CI**, **Cronicle** (a button that runs an event), **Container registry** (repositories, tags and the newest version of an image over the OCI Distribution API) and **Synapse**. Network: **Caddy**, **Keycloak**, **Wazuh**, **MySpeed** and **UptimeRobot**. Home and files: **SFTPGo**, **Syncthing Relay**, **BookStack**, **Wiki.js**, **Trilium**, **Memos**, **KitchenOwl**, **LubeLogger**, **Planka**, **Traccar** and **Anchor**. Feeds and messages: **Readeck**, **Steam**, **Mastodon**, **Lemmy**, **mailcow** and **Stalwart** (1.0 and newer: the mail queue with the reason, accounts and domains over JMAP, retry and remove). Some were built from the documentation of the service and not yet run against a live instance; each wears the beta badge until somebody confirms it.
- **The saved bookmarks of a Readeck card** can be found in Ctrl K.
- **Two messages for a UPS**, under Notifications: "A UPS runs on battery" and "A UPS is back on mains", sent when the NUT card sees the mains go and come back.
- **The version check covers 30 more services.** Their connections say when their project has a newer release, among them BookStack, Memos, Stalwart, SFTPGo, Synapse, Traccar, Trilium, Wazuh and Woodpecker CI, and some of the 0.50 services such as rclone, ESPHome and PeerTube.

### Changed

- **The card style follows you everywhere.** The style chosen under Appearance (Flat, Outline, Calm, Neon edge, Liquid glass) is now drawn on the boxes of the settings and System, on sheets, dialogs, menus, the search behind Ctrl K and the assistant too, as 1984 already did. A board with a style of its own changes its own cards only. Whatever stands over other content keeps a covering ground in every style.
- **1984: the topology plan.** The links were one pixel, dotted or dashed, and vanished in the dots of the desk. Now each link is a black line of 2 px, 3 px when busy and 4 px when full, with a border of paper, a link that is down is dashed, the tags with the rate are square, and the plan stands on a calm grey. How busy a link is reads from its width, without colour.
- **The accent in the light theme.** The accent is darkened in its own hue until it reads as text on the light page (cyan becomes `#0b798a`), your own colours included, and lightened the same way in the dark theme when it needs it. The accent a theme brings for light or dark is left as it is. The shade follows the switch between light and dark without a reload.

### Fixed

- **`/go/<name>` and Ctrl K find an app tile that opens the address of its connection.** A tile without a link of its own that follows a connection has its address only from the connection; `/go`, the suggestions of the browser and Ctrl K looked at the tile's own link and fell back to the search.

### Security

- **A kept answer is no longer shared between sign-ins, and an error is not kept.** The request cache of the integrations left the credentials out of its key, so two accounts at one address could be given each other's answer, and it held a 401 or 429 for the seconds of the cache. The key now carries a digest of the credentials, and only answers below 400 are kept.
- **The dependency audit accepts one advisory, until 31 December 2026.** GHSA-gcqx-w48m-w2h4 (deepmerge lets `__proto__` through) is reached only while the interface is built, through a build tool that merges its own options, nothing of it is in the image, and no fixed version exists. The entry names its package and ends on its day, after which the audit is red again.

## 0.50.0 (2026-10-28)

### Added

- **1984**, a look that draws the whole of nexdeck as an early desktop. Every card is a window with a striped title bar, a close box and a hard shadow, the bar is a menu bar, the page a dotted desk, titles are set in a pixel type, dialogs have a title bar, a question is an alert box and the sign-in a dialog. Black on white, and the same inverted for the night. A yellow card hatches its title bar, a red one turns it black behind a double frame, and the status dots are pixel symbols, so a status never rests on colour alone. Under Appearance you choose how a yellow or red window shows it (coloured symbols, **A touch of colour**, or **Pattern only**), logos in colour or in black and white, the desk (dither, pattern or grey) and whether the pixel type sets titles only or everything. The style sheet and the type are fetched the first time 1984 is shown, never with the first visit, and no other look changes. The last look a browser saw is painted before the server answers.
- **Light and dark follow the system at once**, while the page is open, and can follow the **clock** instead: two times of day, for each account and for each wall display link. A link already on the wall can change its look without a new token.
- **A card style "Calm"**: a quiet sheet a shade off the page, a hairline, small capitals for the title, no glass, no shadow, and a steady red frame for a card that is down. The look **Quiet desk** puts it together with Graphite and Geist.
- **A type for the interface**, under Appearance: Inter as shipped, the system's own, IBM Plex Sans, Atkinson Hyperlegible Next, Geist, JetBrains Mono and Pixelify Sans. They are served by nexdeck itself, and the files of a type load only when it is shown.
- **Your own colours**: under Appearance, "Make your own colours" opens an editor for the fifteen colours of a theme, for dark and for light, each with a picker and its hex, starting from the theme you chose. The page shows the colours as you pick them, a small board beside the editor shows both, and a colour that is hard to read says so.
- **A card without its head, a card without its frame**, two switches under a card's Look, for a clock, a search or a line of text that should stand free. A card like that shows a dot in its corner when it is not well.
- **A logo from the service itself.** A card or connection without a logo shows the one its service names for itself: nexdeck reads the start page of the address the card opens and takes the icon from that same host.
- **Copy cards.** The move menu of a card in edit mode switches between moving and copying, onto the same page or onto a page of another board. A copy takes connection, title, icon, link, view, options, colour and size, but not the history or the check of the original. A group, tabs or key figures take copies of the cards they hold, those you could make there; the message names what stayed behind.
- **Hide a card on the phone.** A switch in the card settings leaves it out of the stack a phone shows; the wide board, a tablet and a wall display keep it. A second switch, on from the start, brings it back while its frame is red.
- **Swipe between pages.** On a phone a sideways swipe turns to the next page of a board or the one before. A wall display with several pages turns them the same way, on a wide screen too, and a page turned by hand starts the rotation's time again. Not while the board is arranged, and not on something that moves sideways by itself.
- **Number keys for app tiles.** An app tile can have a key from 1 to 9, one tile per key and board, set in its settings. On the board the key opens the tile as a click would. `?` shows the keys as small marks on the tiles. A key given twice is refused with the name of the tile that has it.
- **Weather**: the next 12 or 24 hours as columns of temperature with the chance of rain, night hours shaded and sunrise and sunset marked; the air quality (European AQI); the UV index with the peak of the day; and pollen (Europe only). The air data comes from Open-Meteo. All four are off for a card until it asks for them.
- **Calendar as a week or a month.** The calendar card takes a View: the list as before, a week of seven days with their times, or a month with today marked and the entries as dots on a narrow card and as bars on a wide one. Each entry wears the colour of its source. The arrows page for the viewer alone, and a click on a day lists its entries.
- **A new Integrations page**, under System: the counts are filters (failing, updates, without a card, muted), failing connections come first and then those with a newer release, and there is a list by category, kept per browser. A connection without a card leads to the library of the home board, already searching for its service. The catalog behind "Add an integration" is a window with a search that has the focus as it opens, categories with their counts, a tile for each service and a switch for hiding betas.
- **Found in your network**, at the top of the catalog: services that the inventory knows from Docker, Portainer, a Synology and Proxmox, that have an adapter and no connection yet, with address and port filled in. "Connect" opens the sheet; "Ignore" is kept until "Show again". Nothing is asked of the network.
- **Short names.** Every app tile answers to a short name, taken from its name until you give it one in its settings. `/go/<name>` opens the tile; `/go?q=<words>` opens a tile by its name or searches with the words. Signed out, it sends you to the sign-in and back.
- **nexdeck as a search engine of the browser** (OpenSearch): Chrome, Edge and Firefox can add it, and a short name typed in the address bar opens its tile, other words open the search. While you type, the browser gets suggestions: tiles by short name first, then cards. Safari cannot add search engines this way; the settings say so.
- **API tokens that only read.** A token has an access, "Read only" or "Full". A read-only token can call GET, HEAD and OPTIONS and is refused with 403 for everything else, and so are the three reads that set something going. New tokens start read only; tokens made before keep full access.
- **22 new integrations**, all beta: **aria2**, **pyLoad**, **Jackett**, **Ombi**, **slskd**, **Kodi**, **Owncast**, **PeerTube**, **rclone**, **Stash**, **xTeVe**, **Your Spotify**, **Spoolman**, **Moonraker**, **openHAB**, **Homebridge**, **Node-RED**, **ESPHome**, **Tasmota**, **Shelly**, **OpenDTU** and **Fronius**. Downloads and their queues (aria2, pyLoad, slskd), indexers and requests (Jackett, Ombi), what plays, who is live and what was listened to (Kodi, Owncast, PeerTube, Stash, Your Spotify), files on their way (rclone, xTeVe), filament and printers (Spoolman, Moonraker), and the house (openHAB, Homebridge, Node-RED, ESPHome, Tasmota, Shelly, and the solar power of OpenDTU and Fronius). Buttons where the service has something safe to press: pause and resume, approve and decline, play and stop, a scan, a relay, a limit, an inject node.

### Changed

- **FRITZ!Box with a user, out of beta.** The connection takes an optional FRITZ!Box user. With one, the state of the line, the address, the uptime and the current rates come over TR-064, which also works when the box sits as a modem or bridge in front of another router and when it does not transmit its status over UPnP. Confirmed against a 6591 Cable in bridge mode, with and without a user.
- Demo mode on the Integrations page is a slim line while it is off, instead of a box that pushed the connections below the fold.

### Fixed

- **Menus on home pages** hung off an element at the left or right edge of the screen ran out of it. They are moved into view now.
- **The text on the accent** is light or dark by contrast, as the accent is drawn. On a fresh installation in the light theme it was white on light cyan, 1.7 to 1.
- **FRITZ!Box in bridge mode** said "Uptime 0s" and painted the connection card red, because over UPnP such a box does not dial in itself. The card stays grey now, leaves the uptime out and says that a user shows the state of the line.
- **FRITZ!Box hints**: when the box does not transmit its status over UPnP, the card names that switch instead of "Allow access for applications", which is a different one. `https://` on port 49000 says that this port speaks http; it said "could not be reached" while the box answered every time.
- On a home page, a comparison with **the day or week before** laid it an hour off on the day after the clocks changed, and the last hour of the 25-hour day fell off the end. It now lies on the same clock times.

### Security

- **The picture relay sends only the paths an integration names.** `/widgets/{id}/image?path=` sent any path starting with a slash to the service with the credentials of the connection, so anybody who may read a board, a wall display included, could set off a request with side effects, such as marking a title as watched in Plex or starting a library scan. Now an integration declares the shapes of its pictures (Plex, Jellyfin and Emby, Frigate, Reolink, nexcanvas, nexcrate and Kodi), and anything else is refused before the cache and before the service is asked: no `..`, no encoded or doubly encoded path, no address inside a value. An integration that names none relays none.
- **API tokens can be read only**, and new ones are (see Added).
- **A redirect to another place takes no credentials along.** When a service answered with a redirect to another host, another port or from https to plain http, nexdeck followed it with the API key, token or session cookie of the connection in its headers; only `Authorization` was dropped. Now such a hop keeps none of them, and a request with a body (a sign-in sent on with 307 or 308) is not sent there at all, the card says "The service sent the request on to …". A redirect within the service still carries them, including plain http raised to https on the same host, on any port.

### Upgrading

The database gets two migrations, 25 and 26: a column for the access of a token, and the times of light and dark for accounts and wall displays. Tokens made before keep full access, and wall displays made before stay dark, as they were. Going back to 0.49 works; the columns stay unused, and a token made read only has full access again there.

## 0.49.0 (2026-10-25)

### Added

- **Chronicle**, in the account menu: what changed, newest first, one heading a day. Cards that turned yellow, red or green again, services that stopped answering and came back, maintenance, a service that runs another version, containers that restarted or were created anew, and for administrators the changes made in nexdeck: connections and cards added, changed and removed, sign-ins and refused ones. Filters for the kind of line, 24 hours to a year, and words. A line about a card leads to it. Administrators see every line, everybody else the lines about boards they may open. Kept for a year (`NEXDECK_KEEP_EVENTS_DAYS`).
- **What happened**, a new card: the latest lines of the chronicle from every board of the board's owner, or only its own.
- **Daily report**, a new card and a message: what happened in the last 24 hours and what is still red. The message goes once a day, at 7:00 or the time set under Notifications, to every channel that subscribed to "The daily report", and to no other.
- A yellow or red card says **since when** next to its reason ("since 14:32"), also after nexdeck was restarted, from the chronicle.
- **A backup that is too old** turns the card yellow: Backrest, Kopia and Duplicati hold the last good backup of every plan, source or job against a limit of the connection, 26 hours unless set otherwise, and say "Too old". Told once, as "A backup is too old".
- The **Updates** card says how old the newer release is.

- **Needs attention**: the Problems card grew into a card that says what needs a look, from every board of the board's owner. It lists the cards that are yellow or red with their reason, the services whose check fails, and the warnings of the bell the owner has not read yet, red before yellow and the newest first, each with its board and since when. A row leads to the card on its board, or to the service if the card is told to. What does not fit becomes "Show 16 more" and opens the whole list. The card takes the colour of the worst it lists; when nothing is wrong it says so, and how many cards and checks it looked at. Waiting updates stand on a quiet line below and never colour it. The owner can mark a warning of the bell as read right on the card. On a wall display behind a kiosk link a row leads to a card on the same board only.
- **Maintenance**: an administrator puts a connection, or a single app tile, into maintenance for one to eight hours or until a time, from the wrench on the card. Until then nothing about it is told, in the bell or on any channel, and no outage is opened; a service that rejects its credentials is still told. The cards keep showing what they read and say "Maintenance until 22:00". The availability bars draw the time grey and leave it out of the share of time a service was up, and an outage that outlasts the maintenance counts from its end. The attention card leaves what is in maintenance out and names it on a quiet line. `POST /api/v1/maintenance`.

- **Ask nexdeck**, a chat for administrators: the ✦ next to the bell, or a question typed into Ctrl K. It answers from what nexdeck already knows: the cards and their colours, the chronicle, the checks and the history of a number, and says under the answer where it looked; a chip leads to the card or the chronicle. It never presses a button. It puts the button in front of you with what it would hit, such as the streams that end when Plex restarts, and you press it; a dangerous one asks a second time, and the action log notes it was pressed in the chat. A container's log, from Docker, Portainer or a Synology, is read only after you allow it, for that container in that conversation, and passwords, tokens and keys in it are masked before it goes out. Conversations are kept for 30 days and can be deleted. Off by default: an administrator chooses the provider under System, Assistant, either Claude or a service in the OpenAI form, such as Ollama or LM Studio on the home network, and picks the model from the list the service offers; Claude starts on Sonnet. The chat says whether questions leave the house; the keys and passwords of the connections never do.
- **History over months.** nexdeck keeps hour averages for 90 days and day averages for two years, each with its lowest and highest, of every number of every card, and besides them the share of each volume, pool and disk (Synology, TrueNAS, Glances, Proxmox Backup Server, OpenMediaVault, Unraid, nexcrate) and how long each backup took (Backrest, Kopia, Duplicati). A chart card has buttons for 24 hours, 7 days, 30 days and a year, each viewer their own: the average as a line, the lowest to the highest as a band behind it. `NEXDECK_HISTORY_HOUR_DAYS`, `NEXDECK_HISTORY_DAY_DAYS`.
- **Forecasts.** A line through the last 30 days says when a volume, pool or disk is full, when a number reaches the "Red from" line drawn for it (or "Yellow from"), and when a backup takes longer week by week. It stands as a quiet line at the foot of the card ("Volume 1 full in about 32 days, around 25 Nov"), and a chart over 30 days or a year carries it on, dashed, to the limit. A line that fits the points badly, or one more than half a year away, says nothing. Under 14 days it is told once, as "Something is full or reaches its red line soon", and written into the chronicle; again only after it rose above three weeks.
- The **Updates** card takes **Arcane** and **Dockhand** as container sources too (#51): the containers whose image has an update, as each last checked, without their buttons. One that has not checked yet says so instead of everything being up to date.
- **What runs on what.** nexdeck asks Docker, Portainer, a Synology and Proxmox every hour which containers and guests they run, with their addresses and published ports, and works out which service runs in which: the same address and port is taken as given, a name that only looks alike is proposed for a yes or a no. An address behind a reverse proxy (port 80 or 443) says where the proxy runs, so it places nothing, unless a Nginx Proxy Manager connection tells where it forwards that address: then the real machine and port count. A guest Proxmox gives no address for is known by its name on the network, and a column is called after the machine (docker-live), not after the connection that reads it (Portainer). A proposal that no longer fits goes again. Under System, Inventory everything stands as a tree, host, then its containers and guests, then the services in them, and beside it as a map, one column per machine with its containers and guests and what runs in each; a name leads to its diagnosis, and an app tile on its connection stands in it instead of on its own. A connection and an app tile have a field "Runs on / needs" for what nexdeck cannot see itself, such as a service that needs the database of another; a relation that would go in a circle is refused. Administrators only.
- **One message for an outage that takes others with it.** When a host, a container or a guest goes down, what runs on it waits a moment, and then a single message goes out: "Synology is down, 9 services affected", with the list. The others are not told one by one, and their coming back stays quiet too. Their cards say "because Synology is down" instead of their own reason.
- **Why is it broken?** A red or yellow card, a row of the attention card and a line of the chronicle have a "Why?" that opens a page of the service, for administrators: since when it is in trouble, or from when to when it was; what happened in the two hours before, to it and to everything it runs on, marked with what that was; what it hangs on and what hangs on it; its check and its cards; the log of its container, read only when asked for and with passwords, tokens and keys masked; and a runbook, a few lines in Markdown and a link to a longer guide, written once for the next time. When something it runs on is down, the page says so first. The buttons of its container stand there too, each asking first with what it would hit, and "Explain it" hands the page to Ask nexdeck, which can also look up any service's page by itself. Nothing repairs itself. The inventory leads to the page of every entry.
- Restarting, stopping or shutting down a container or a guest says **what runs on it** before the button, also in the chat; for a guest that runs a Docker engine, how many containers go down with it.
- The question before a button says **what it would hit**, where nexdeck knows it: the streams that end when a media server's container restarts, the downloads that stop, the devices a Home Assistant scene switches.

### Fixed

- **A page the browser translated** (Chrome, Edge or an extension) no longer goes blank the next time something on it changes. The translator swaps texts for its own elements, and the page tripped over the texts it no longer found.

### Changed

- Problems cards that exist keep doing what they did: only their own board, no bell, no updates, and a row opens the service. Each of these is a setting of the card now. New cards start with every board, the bell, the updates and the card on its board.

### Upgrading

The database gets nine tables, for maintenance, the chronicle, the assistant's conversations, the hours and days of the history, the containers and guests with what runs on them, and the runbooks, and its version 24, which writes the old answers into the existing Problems cards. Going back to 0.48 works; the tables stay unused.

A Backrest, Kopia or Duplicati connection whose backups run less often than once a day turns its cards yellow after the update: raise "Too old after (hours)" in its settings, to about 200 for a weekly one.

## 0.48.0 (2026-10-24)

### Added

- **Key figures**, a new basic card: numbers from several connections in one grid, such as the processor of the NAS, the downloads in SABnzbd and the blocked queries in Pi-hole. Each tile is a number card of the page with its value, unit and colour, and keeps its own settings: which row it shows, its link, its history, and the yellow and red lines, which colour the tile whatever the card's view and stand in its settings while it is a tile. Cards are picked in the settings, dragged in while the board is arranged, or added straight into the grid from the last tile, which offers only cards that show a number. The grid works out its rows from the number of tiles and the shape of the card, or keeps to two, three, four or six across. A yellow or red tile is tinted, has a coloured edge or a dot, and can draw its history behind the number. Made for wall displays.
- **Countdown**, a new basic card: the days until a date, such as a holiday, and hours and minutes in the last two days when a time is set. Every year for a birthday; once the day is past it counts the days since or says that it is here.
- **Timer**, a new basic card: start, pause, go on, reset, a minute more, and quick picks that start at once, such as a kitchen timer on a wall tablet. It runs in the browser, each browser its own, and keeps running across a reload. When it is done the card flashes until somebody taps it, and rings for a minute unless it is set to flash only.
- **Uptime Kuma by status page.** The Monitors card and the Up and down card can keep to the monitors of one status page: its slug, the last part of its address, as in `/status/home`. The card then leads to that status page. Uptime Kuma lists its status pages only to a signed-in user, so the slug is typed, and one it does not know is said as such. Works with Uptime Kuma 1.23 and 2.x.
- The **Up and down** card names the monitors that are down, and takes a name filter like the list.
- **Uptime Kuma** is no longer a beta: its cards were seen against a real instance.
- **Pages in a new order** (#50): under Board settings, Pages, every page has a handle; drag it, or press the arrow keys on it, as in the list of boards. The tabs follow at once.

### Fixed

- **Uptime Kuma**: groups and push monitors showed "-1 ms"; they now show no time. Node's own lines in the metrics (its version, among others) counted as one more monitor, called "?", that was always up. With a name filter, the card still went red, and counted up and down, over monitors the filter left out. A monitor that is pending turns the card yellow.

### Changed

- "Yellow from" and "Red from" of a number card are worked out in every view, not only for the dial, the LEDs and the digits. Only those drawings and a tile of key figures show them, so a card on the board looks as it did.

### Security

- **undici 7.30.1** and **serialize-javascript 7.1.4** in the test and build tools, for advisories published after 0.47.0. Neither is part of the image.

### Upgrading

Nothing to do. The database does not change.

## 0.47.0 (2026-10-23)

### Added

- **Name and logo** under System, Appearance: the installation's own name and logo stand where nexdeck's do, in the browser tab, the bar, the sign-in page, the installed app and on wall displays. The logo is an SVG, PNG or WebP; the icons of the installed app are drawn from it in the browser. The tab can keep nexdeck's icon, and the board's name can stand in front of the installation's. "About nexdeck" keeps saying nexdeck. The sign-in page shows both, so they are public. The logo goes into every backup.
- **Versions of your services.** The Updates card has a new source, connected services: each service whose version is behind the newest release of its project on GitHub gets a row, with the version it runs and the newer one, linked to its release notes. Every connection, only the ones picked, or none; a switch shows the ones up to date as well. Under System, Integrations every connection shows the version it runs and how it stands. The running version is what the service already says when its connection is tested; both are looked at every six hours. GitHub is asked only while **Check for updates** is switched on under System, About, which is off by default: the projects asked about tell GitHub which services run here. Switched off, the version each service runs still shows. 64 services are compared, among them the *arr apps, Jellyfin, Home Assistant, Immich, Traefik, Grafana and the nexapps; services that publish no releases on GitHub (Plex, Synology, UniFi, Proxmox) show the version they run.
- **Groups you drag cards into.** While the board is arranged, a card dragged onto a group goes into it, and a card inside is dragged out again onto the board, into another group or into the side bar. Inside a group every card has a width and a height of its own, set by two buttons at its foot: a wide "Now playing" beside two small cards. The group grows and shrinks with what it holds, and the cards under it move down. A group whose cards have no size of their own yet looks as it did.
- **A side bar per page.** Left or right of the board, narrow or wide, switched on above the board while it is arranged. Cards are dragged into it and out of it like into a group, each as tall as you set it. It stays in place while the page scrolls, stands over the board on a phone, shows on wall displays, and travels with the board's YAML.

### Fixed

- A kiosk link showed a **topology page** as an empty page. The wall display now draws the network plan, read-only.
- The **Add page** dialog lists the kinds of page one under the other. Three side by side broke every line after two words, and the "For Home Assistant" label over two lines.

### Changed

- A network plan is loaded when its page opens, not with every board: the first load is 15 kB lighter.

### Upgrading

Nothing to do. The database gains a column for the side bar; 0.46.0 still starts on it. Updates cards that are already on a board take the connected services as a source as well, and show them once Check for updates is switched on under System, About; a card set to "None" under Connected services stays as it was.

## 0.46.0 (2026-10-23)

### Added

- **Six new TrueNAS cards** (#49), as a beta, for TrueNAS 25.04 and later over https:
  - **Interfaces**: every interface with its link, address, link speed and live traffic. The traffic comes from the realtime figures the System card already reads, so TrueNAS is asked for nothing new.
  - **Apps**: every app with its state and version, crashed ones first, then those with a newer version or newer images waiting. A row links to the app's web page where it has one.
  - **Disks**: every disk with its temperature, model, pool and size, yellow and red from 50 and 60 °C for spinning disks and 70 and 80 °C for flash, or earlier where the disk names a lower limit of its own. Read at most every five minutes, because every reading reaches the disk; on 25.04 a sleeping disk is left asleep.
  - **Data protection**: snapshot, replication, cloud sync, rsync and cloud backup tasks with their last run, failed ones first and with TrueNAS' reason. Each kind can be switched off, and then it is not read.
  - **Services**: the services set to start with TrueNAS, such as SMB, NFS and SSH; red when one of them is stopped.
  - **VMs and containers**: virtual machines and Incus containers with their state, CPUs and memory.
- The **System** card shows a waiting TrueNAS update or a pending reboot. TrueNAS asks its update server for that, so it is checked every six hours, and not at all when the row is hidden.
- The **Pools** card shows each pool's last scrub or a running resilver, and turns a pool yellow when its last scrub found errors.
- Three new kinds of notification: a disk running hot, a backup task that failed and an update waiting on a server (TrueNAS itself or one of its apps). A failed task and an update are told when they appear, not about what was already there when the card was added.

### Security

- **DOMPurify 3.4.17** (was 3.4.16), for GHSA-c6gr-qvv4-5v3f, GHSA-cg2g-xh64-v4q7 and GHSA-mrv2-3pqr-j5jr. It cleans what a note card makes of its Markdown before the card shows it.

### Upgrading

Nothing to do. The new cards need TrueNAS 25.04 or later, reached over https, and a key with the Read-Only Administrator role.

## 0.45.0 (2026-10-20)

### Added

- **A page for your home**, as a beta. A third kind of page, next to cards and the network plan, for Home Assistant: its controls on a free surface instead of the card grid, under headings of your own, each drawing grown or shrunk by its corner. Lamps (ten styles; tap, drag to dim, hold for brightness, white and colour), thermostats (ten styles; swipe or turn to set the target, a tap for mode, presets and recent history; the room read by the thermostat or a sensor you choose), covers (six styles, open, close, stop, position and slats; several on one card with positions of your own), scenes and scripts (pill or tile, several as a bar or a grid; when a scene last ran, whether a script runs), switches and plugs (six styles, with the power of the device, a question before switching off if wanted, several on one card with their total), doors and windows (five styles, many on one card or a house), temperature and humidity (four styles, rooms in a list), a card of hints (a window open where the heating runs, humidity from 65 %), and statistics cards from the long-term statistics (six styles, 24 hours, 7 or 30 days). The lists to pick from leave out settings, diagnostics and whatever Home Assistant hides. Every element can carry a name of its own, keeps its place when it is renamed in Home Assistant and follows the card style under Appearance. On a phone every heading keeps its elements under it; a wall display switches them when its kiosk link allows actions. The server calls only the services of these controls and only for elements on the page, with their values bounded. The lists come from Home Assistant's registry, which needs a token of an administrator.
- While arranging a home page, guides line elements up with each other, the bar at the foot splits what goes onto the page from the page and the board, and the tools of an element show where the pointer is.

### Fixed

- **Proxmox cards stayed empty when the token was short of rights** (#48). With Privilege Separation on, Proxmox still lists the node to a token without `Sys.Audit`, but without CPU, memory or disk, and gives a token without `VM.Audit` an empty guest list. Both are an ordinary answer, so the node card read CPU 0 % and the guest list showed nothing. The node card and the guest cards now say which right is missing, the map shows such a node as online instead of 0 %, and the connection test names the missing rights, read from the token's own permissions. A cluster that really has no guests still shows an empty list.

### Security

- **certifi 2026.10.19** (was 2026.7.22). The older bundle of certificate authorities still trusted emSign roots whose intermediate keys were compromised (GHSA-6q48-6c7w-9gw2). It decides which servers nexdeck trusts when it reads a service over HTTPS.

### Upgrading

Nothing to do. The database gets one column for home pages (migration 22) when nexdeck starts; 0.44.0 runs on it as well.

## 0.44.0 (2026-10-20)

### Added

- **Pulse** (#47), as a beta. Three cards: an overview with the active alerts and what Pulse watches (nodes, VMs, LXC and Docker containers, how many resources are critical or need attention), **Needs a look** with the resources Pulse is not happy with, worst first and with the reason, and the **active alerts**, critical first, acknowledged ones on request. A token with Pulse's preset Kiosk / Monitoring (`monitoring:read` alone) is enough; the cards only read. Pulse 6.0 or newer, the Needs a look card 6.5 or newer. Run against a fresh Pulse 6.5.0 with a Docker agent, not yet against Proxmox.

### Upgrading

Nothing to do. No change to the database.

## 0.43.0 (2026-10-19)

### Added

- **A page can be a network plan.** When a board gets a new page and there is a UniFi connection you may use, the page can be a topology instead of cards. It shows the gateway, the switches and the access points as a tree, each hung on the device and port it uplinks to, with the traffic of every link running in both directions, its load as colour and the age of each value. Wired clients join one by one from a list; devices the console reports later wait under "Found" and never move the plan by themselves. Cards can be dragged to a place of their own, the plan zooms and pans, and the display menu chooses curved or straight lines, dots, dashes or a still line, and when the values show. On a phone the plan is an indented list. Rates come from the port counters of the console's classic API; a switch reports about once a minute, the gateway every few seconds. UniFi only for now.
- **Liquid glass.** A fifth card style under Appearance: thick glass with a rim the light catches and a glare that follows the pointer. In Chrome and Edge its edge bends the background behind it; Safari and Firefox show the glass without the bend. The bend can be switched off for an old wall tablet.
- **A board can draw its cards in a style of its own** (Board settings > Look), over the one under Appearance: liquid glass on the wall display, flat on the desk.
- **Three loud backgrounds**, Prism, Lagoon and Sunset, for a board in liquid glass.
- **A colour for every card.** In a card's settings: none, one of eight (accent, red, yellow and green follow the theme), the main colour of the card's logo, or a colour of your own; shown as a frame, a tint or the whole card. A card that is down keeps its red frame.
- **The app tile as a big icon.** Display: a row as before, or the name over a large logo, best on a square tile. Reachability as a dot in the corner or as the availability bars along the bottom.
- **Logos in every container list**, from the image's name (`lscr.io/linuxserver/qbittorrent` is qBittorrent) or a `nexdeck.icon` label on the container: Docker, Synology, Portainer, Komodo, Dockhand, Arcane and What's up Docker. A container nobody knows keeps its dot.
- **Cards tip towards the mouse pointer.** Each account can switch it off in its profile; never on a touch screen or when the system asks for less motion.

### Fixed

- **Two pages of one name shared one address**, so the second could not be opened. Every page now gets an address of its own.
- **The add-page dialog says why its button is off** while the name is empty.
- **A big number such as "535.7 KB/s" broke after the slash** on a narrow card. It stays on one line and shrinks only when its figures need it.
- **The keyboard focus showed nowhere** in the field of the search card, the player's library and the page picker of the phone's bar.
- **A logo that is nearly black on a dark page** (or white on a light one) is shown in its other variant when the collection has one.
- **The title of the Now playing card** was nearly invisible in the light theme over the picture behind it.

### Security

- **Container log lines in the board stream** went to everybody who may look at the board, a view share or a kiosk display included, while the log routes ask for the right to act and for the Docker connection. Each line now goes only to a connection that may read that log.
- **The sign-in limits counted the second step and the forgotten password** in the same buckets as the password, so a sign-in as "2fa:admin" filled the administrator's second step. Each kind of attempt has its own bucket now.

### Upgrading

Migrations 20 and 21 add a column to the accounts (`users.tilt`) and two to the pages (`pages.kind`, `pages.topology`). Nothing to do.

## 0.42.0 (2026-10-18)

### Added

- **The command palette finds the links on the board** (#46). Entries of a Bookmarks card, Button cards that open an address and the saved links a Karakeep, Linkwarden or Linkding card shows appear as a "Link" group, found by title or address and opened on Enter. The palette reads what the cards already show and asks no service for more. As before, only the cards of the open page are searched.

### Upgrading

Nothing to do. No change to the database.

## 0.41.4 (2026-10-16)

### Fixed

- **The nexpaper Deadlines card names a contract's last day to cancel.** nexpaper 1.4.0 and later also sends that day for a contract with a notice period (its end minus the notice). The card showed it as the raw word "notice"; it now reads "Last day to cancel". Older nexpaper versions never send it, so nothing changes there.
- **A board dragged to a new place in the board list stays there.** On a slow server the list fell back to the old order between letting go and the server's answer, so the row jumped back and then over again.

### Security

- **Apprise 1.13.1** (was 1.9.5). Older Apprise passed the auth headers of a notification channel on when the service redirected to another host (GHSA-856c-92hv-3vxx). It touches channels whose URL carries headers or a login.

### Upgrading

Nothing to do. No change to the database.

## 0.41.3 (2026-10-13)

### Fixed

- **NextDNS, Technitium and the other cards that are a dial by default can show the plain number** (#44). Their View list had no such choice, and a board set to show the number kept the dial. The new choice "The number" draws the value large with the rows under it. Cards already on a board stay as they are. The other cards that start as a dial are Pi-hole, AdGuard Home, Immich storage, Nextcloud storage and PeaNUT. Thanks to @naamah75 for the report.

### Upgrading

Nothing to do. No change to the database.

## 0.41.2 (2026-10-13)

### Fixed

- **A crowded bar on an iPad held upright** (#40). With many pages the search field was squeezed to the width of its icon and still showed Ctrl K, which ran under the bell. The field now goes by its own width: narrow, it is a search button and nothing more.
- **A long board name broke onto two lines** in the bar. It stays on one line now and is cut short if need be.
- **A page added last seemed missing** when the row of pages no longer fit, because nothing said that the row scrolls. It now fades at the side where more pages are, with an arrow there to turn it on, and the page shown is always scrolled into sight. Thanks to @bluedsticker for the report and the screenshots.

### Upgrading

Nothing to do. No change to the database.

## 0.41.1 (2026-10-12)

### Fixed

- **The blur of iPadOS 26 came back over the bar when My settings or System opened, and after signing in** (#40). In the app installed on the Home Screen, the settings and the system brought a bar of their own and the sign-in page had none, so each of these ways took one bar down and put another up, and the blur stayed until the app was started again. There is now one bar for every page, built once and filled by each page. On the sign-in page it holds the language buttons: bare in a browser tab, as before, and solid in the installed app. Thanks to @bluedsticker for the report and the screenshots.
- The back arrow of My settings and System goes straight to the home board instead of through the page that only passes you on.

### Upgrading

Nothing to do. No change to the database.

## 0.41.0 (2026-10-12)

### New

- **Apps set up once and placed as tiles on any board** (#37). System, Apps keeps the catalog: an app with its name, icon, description and every address it is reached by, each with a label, such as through the proxy, over Tailscale or directly. A tile picks an app and the address it opens; changing the app once changes every tile. Apps are placed straight from Add widget, and a tile can be saved as an app from its settings. Thanks to @bluedsticker for the idea.
- **Automatic address by network** (#37). An app names one address for home and one for the road, and a tile set to Automatic opens the home one in the home networks of System, Home network and the other one everywhere else. The networks can be named there without switching the sign-in without a password on.
- **Every number card can be a dial, LED bars, seven segments or a chart** (#39). The choice is the same on every card whose big number is a measured number, 181 of them; a dial used to be offered on 22. LED bars run across or upright. Full at and Empty at set the span of the dial and the LEDs, and Yellow from and Red from colour them; red below yellow means low numbers are the bad ones. Thanks to @naamah75 for the request.
- **A chart says how far back it reaches** (#39): the last hour, six hours or a day. A card that records one number can be a chart too.

### Fixed

- **A chart of a day showed only its second half.** The browser keeps the last 120 points of each metric for the sparklines, and a day arrives thinned to 240. A chart now asks the server for its own stretch, and again every minute.

### Upgrading

Nothing to do. The app catalog is a new table, created on start; going back to 0.40.0 leaves it unused, and tiles that follow an app then show their own name and link, which are empty for a tile placed from the catalog. The colour lines of the number drawings colour the drawing only; the status of a card, which the problems card and the notices read, stays what the service says.

## 0.40.0 (2026-10-12)

### New

- **Papra** (#42, beta): documents, their size and the trash of an organization, the latest documents with their tags, and every organization the key can see. Read only, with an API key that has Read organizations and Read documents; the organization by name or ID, or the first the key can see. Thanks to @tilwegener for the request.
- **FortiGate** (#41, beta): processor, memory, sessions and the FortiOS version; interfaces with link, address, speed and traffic; IPsec tunnels by their phase 2 selectors; the HA cluster with its primary and whether the configuration is in sync. Read only, with the token of a REST API administrator sent as a bearer token, and an optional VDOM. Interfaces named in the card turn it red when one loses its link. Thanks to @tilwegener for the request.
- **Badges on JSON API value cards** (#38): up to four small values from the same answer at the foot of the card, one per line as label | value path | unit, like the chips of a native integration. A number the answer sends as a number is rounded, text stays as it came; a path that finds nothing leaves the card standing. Thanks to @naamah75 for the request.

### Fixed

- **Deleting a board brought the blur of iPadOS 26 back over the bar** in the installed app (#40). The way home led through a page without a bar; it now goes to the start board directly, and so do the logo and the back button of a board that is not found. Thanks to @bluedsticker for the report.

### Upgrading

Nothing to do. No change to the database. Papra and FortiGate start as beta. Papra was run against a fresh instance, not yet one in use; FortiGate was written against Fortinet's documentation and has not yet met a FortiGate.

## 0.39.1 (2026-10-11)

### Security

- **The Secure flag of the cookies takes `X-Forwarded-Proto` only from a proxy named in `NEXDECK_TRUSTED_PROXIES`.** While that list was empty, nexdeck believed the header from every sender, so anybody could decide whether a cookie carried the Secure flag. Now nobody is believed out of the box: the scheme is the one the request came in on. Of a named proxy the right-most value of the last header line counts, `http` or `https` in any case (`ws` or `wss` on a WebSocket). The redirect address of the sign-in already followed this rule.
- **Signing in on the home network behind a proxy that adds its own `X-Forwarded-For` line** (HAProxy's `option forwardfor` does) read only the first line, the one the sender brought along. nexdeck now reads every line, from the right.

### Fixed

- Of several `X-Forwarded-Host` lines from a named proxy the last one counts for the redirect address of the sign-in, not the first.
- The authentik card still shows the scheme a proxy names and warns when nexdeck does not take its word, although nothing else sees the header any more.

### Upgrading

**Behind a reverse proxy that ends TLS, name the proxy in `NEXDECK_TRUSTED_PROXIES`** (its address or network, comma separated), **or set `NEXDECK_COOKIE_SECURE=always`.** Without either, the cookies are sent without the Secure flag from this version on; signing in keeps working. If the home network sign-in already works behind your proxy, the proxy is named and nothing changes. No change to the database.

## 0.39.0 (2026-10-11)

### New

- **A board can be edited as YAML** (#36): Board settings → File → Edit as YAML. The text carries the id of every page and card; one that keeps its id stays the same card, with its check and the history of its uptime bars, one without is new, and one that is left out is deleted. The same checks as an import; connections are matched by name and never created.
- **Delete all notices** (#36), next to "Mark all as read", in the drawer and on the notices page, after a question. `DELETE /api/v1/notices?all=true` takes the unread ones too; without it only the read ones go, as before.

### Fixed

- **The blur of iPadOS 26 came back over the bar** in the installed app after every update (#36). The window with what is new, and every dialog, sheet and the search, laid its dark veil over the bar; in the installed app they now begin below it. Thanks to @bluedsticker for the report and the ideas.

## 0.38.0 (2026-10-11)

### New

- **nexpaper** (beta): Inbox with the oldest documents, yellow from a count or an age; Deadlines of the next 14 days (due, contract ends, warranty ends); Library. API key of scope read, nexpaper 1.1.0 or later.
- **nexdiary** (beta): Diary (streak in days or weeks, written today, entries and notes of the month) and Time capsule (days until the next one opens). Numbers only, never a word of the diary. nexdiary 0.8.0 or later.
- **nexcanvas** (beta): Boards, the ones changed last with a picture each, and Board, one board large and live.
- **nexbrand** (beta): Clients, and the latest versions of their design sets.

### Changed

- **The problems card names what is wrong** (#35): a row lists the first red and yellow findings of its card, "+N more" when there are more, and links to the card's own address, the one it reports, or its service. Thanks to @GeOppenheimer.
- Pictures that a service draws as SVG pass the image route only when the adapter declares it; they are checked for script (the words of a title aside) and served with a sandboxing Content-Security-Policy. Every other SVG is still refused.
- A card of nexcanvas, nexbrand, nexpaper or nexdiary at the address of another app of the family says so instead of drawing noughts; an address with a path is told to drop it.
- Lists can show wide pictures (16:10), blurred in showcase mode; the unit of a value card is translated.

## 0.37.0 (2026-10-11)

### Changed

- **Sign-in follows the blueprint every nex app shares.** System → Sign-in has three cards: password sign-in, the public address and the second factor for everybody; the providers, with a dialog per provider, marks for on, off and set up through authentik, a drag handle for the order of the buttons, and a question with numbers before an issuer changes or a provider goes; and authentik in one step, whose steps say in words why one stopped. The sign-in page shows the password form, "or", and a button per provider. The protocol, the linking and the authentik button are a shared module now, the same code and the same tests in every app.
- **Password sign-in can be switched off** once a provider is active. Administrators can always use their password, so a provider that is down locks nobody out.
- **Linking asks for the password once more**, and an administrator can unlink an account from a provider in the account list, with their own password.
- **New providers trust the provider with the second factor** and create no accounts; providers from before keep what they had. A provider no longer offers the administrator role to the accounts it creates: an entry that gave "guest" keeps it, every other one makes members.
- **"Require a second factor from everybody" holds only accounts with a password**, and not in a session that came through a provider which checks the second factor itself; the API tokens of such an account wait until it sets one up, and the token page says so.
- **The scheme from a proxy** is the right-most value of `X-Forwarded-Proto`, in any case; with `NEXDECK_TRUSTED_PROXIES` set only those proxies are believed. That decides the `Secure` flag of cookies. The redirect address of the sign-in, when no public address is set, takes scheme and host from `X-Forwarded-Proto` and `X-Forwarded-Host` only from a proxy named in `NEXDECK_TRUSTED_PROXIES`; by default from nobody, then it is the address the request came in on.

### New

- **Microsoft Entra ID**, with `common` or `organizations` for several tenants; every token is checked against the tenant that issued it.

### Fixed

- The authentik button no longer creates a scope mapping of its own; authentik's own mappings for openid, email and profile are used. One made by 0.35 or 0.36 stays in authentik and can be removed there.
- A `NEXDECK_SECRET_KEY` shorter than 16 bytes no longer ends in an error 500.
- Restoring a backup made by 0.36 brings its sign-in providers along at once.
- The issuer of a token is compared letter for letter with what the provider's discovery says, `azp` and the expiry are checked, and a signed userinfo answer is verified.

### Upgrading

The provider table gets new columns and a backup is written before (Backups, "before sign-in providers"). Providers set up before keep their redirect address `/api/v1/auth/oidc/<short name>/callback`; nothing changes at the provider. Going back to 0.36 works for this version: 0.36 finds its columns, and whatever it changes is taken in at the next start (another issuer drops that provider's links, as it should have then).

## 0.36.0 (2026-10-09)

### New

- **nginx ignition.** Status with the buttons to reload, start and stop it, the traffic it carries, and the certificates with how many run out soon. Reads with an API token; a token that may write adds the buttons. Requires nginx ignition 2.47.0 or later. Contributed by the author of nginx ignition, and tested against a production instance (#34).

## 0.35.0 (2026-10-08)

### New

- **authentik in one step.** Under System, Sign-in providers an administrator enters the address of authentik and a one-time API token, and nexdeck sets up its side in authentik by itself: a signing key, a scope mapping for the address, the provider and the application, and then adds itself as the sign-in provider "authentik". Every step reports whether it worked and, if not, what authentik answered. Pressing it again updates instead of duplicating, and a second nexdeck next to the first gets names of its own. The token is used for this run only: it is not stored, not logged and not shown again. Whoever would rather not hand over a token downloads a blueprint that creates the same objects. The provider carries `grant_types`, without which authentik 2026.8 refuses every sign-in. A provider made this way does not create accounts; that stays a switch.
- **Link your own account to a sign-in provider.** Under Profile every account can link itself to an enabled provider; afterwards signing in there takes it straight into this account, without a password. Until now a provider either made a new account on first sign-in or turned the person away, so an administrator who signed in through authentik got a second, empty account instead of their own. Linking goes through the provider itself and never through a matching address, because authentik lets every user change their own. An identity linked to another account stays there, and the last way into an account without a password cannot be unlinked.

## 0.34.1 (2026-10-08)

### Changed

- **M3U Editor is out of beta.** The person who asked for it confirmed every card on a real instance (#32).

### Fixed

- **App tiles in a group are one line high again (#33).** 0.34.0 gave every card in a group the height of the smallest card with a body, so the cards on a phone would stop being drawn over each other; a group of app tiles then held tiles four times as tall that scrolled. A group of app tiles, buttons and headings keeps its tiles one line high; a group with other cards keeps the larger floor.

## 0.34.0 (2026-10-07)

### New

- **GitLab.** The projects you follow on GitLab.com or your own GitLab: a **projects** card with the latest pipeline of each default branch, the open merge requests and issues and the last change; **pipelines** of the default branch, of every branch or of the release tags, red ones first and without the merge request pipelines that make up most of the list; **merge requests and issues**, with the reason a merge request cannot be merged yet; and **releases**. Public projects need no token; a token with read_api reaches private ones. Measured against GitLab.com; marked beta.
- **Alertmanager.** The **firing alerts**, critical first, with matchers as a filter and the silenced and inhibited ones on request; an **overview** of what fires and what is kept quiet; and the **silences** in force and still to come, with how many alerts each one silences. Through API v2, also behind a proxy with basic authentication or a bearer token, and in Grafana and Mimir. Measured against Alertmanager 0.34.1; marked beta.
- **Cloudflare.** The **tunnels** with their state, connections and data centres, the **zones** that are active, paused or waiting for their name servers, and a zone's **traffic** over the last day: requests, visits, data and the share answered from the cache. Built from Cloudflare's documentation, including its change of 5 October that took the connections out of the tunnel list; not yet measured against an account, marked beta.

### Fixed

- **The chips under "In and out, mirrored" keep their numbers on a narrow card.** The label gives way and the arrow stays; the second chip used to run past the edge and cut its value in half.
- **A network map with many machines stays readable on a phone or a tablet.** The machines under a node stood in three columns whatever the card, and the map of a cluster with two nodes and nine guests shrank to a font of five pixels with the card empty above and below; the card now takes three, two or one column, whichever draws the map largest.

- **"In and out, mirrored" knows both numbers on every card.** The FRITZ!Box, nexpulse, Speedtest Tracker and rTorrent cards did not say which row was the download and which the upload, so the two chips under the drawing showed no number. A test now holds every card that offers the drawing to it.
- **A group on a phone no longer draws its cards over one another.** The cards wrap to one a row there, inside a box no taller than the wide board made it; each now keeps the height of the smallest card on the board, and the group scrolls.
- **The network map cuts a long detail line before the edge of its box**, as with a switch and its clients, rather than letting it run into the border.

## 0.33.0 (2026-10-06)

### New

- **M3U Editor (#32).** What M3U Editor serves and what its stream proxy carries, read with an API token that only needs the View ability. An **overview** with the streams running now, their viewers and bandwidth, and the playlists, channels and guides, amber when a sync failed or is old; **active streams** with the channel, the viewers by user name (never their addresses), how long it runs and its bandwidth, amber on a failover source or errors; **playlists** and **guides** with their channels and last sync and a button to sync one; and **recordings**, running first, then planned, then the last ones. Custom, merged and alias playlists are listed but counted and synced through their sources. Measured against M3U Editor 0.13.1 with its embedded proxy; marked beta.

### Changed

- **Reclaimerr's leaving soon shows up to 200 titles (#31).** The cap of 50 was nexdeck's own; it reads every candidate anyway.
- **nexlore, nexsift and Reclaimerr are out of beta.** Every card and every button of nexlore and nexsift ran against nexlore 1.5.1 and nexsift 0.10.0; Reclaimerr was confirmed on a real instance by the person who asked for it (#31), notifications included.
- **oauthlib is pinned to 4.0.0.** apprise pulls it in, and 3.3.1 carries two advisories on the server side apprise never uses; a build can no longer fall back to it.

## 0.32.0 (2026-10-06)

### New

- **Reclaimerr (#31).** What Reclaimerr's clean-up rules have marked for deletion, read through its external API with a scoped token. An **overview** with the titles marked, the space they free, the next automatic deletion and the protections, amber when the last sync or scan is old or a task failed; **leaving soon** with the titles that go by themselves first, nearest deadline first, then the ones marked for deletion by hand, each with its size and an open delete request of a user on its row; and the **tasks** with their schedule and last and next run. A title can be postponed, kept, given a fresh timer or protected from the card, and a task that neither deletes nor writes to Radarr and Sonarr can be started. A title Reclaimerr deleted or moved is told as "media was cleaned up". A card whose token lacks a scope names it. Sizes come from the movie or the whole series, so a season or an episode has none. Measured against Reclaimerr 0.5.5; marked beta.

### Fixed

- **An error that names something is translated, with the name kept.** An error on a card without a sentence of its own stood in English in every other language. It is now translated by its wording, and a name in it, such as a missing scope, stays as it is.
- **Times like "in 5 d" are translated into Spanish, French and Italian.** They stood in English on the nexcrate cards; Reclaimerr's use them too.

## 0.31.1 (2026-10-06)

### New

- **Real-Debrid traffic (#29).** Two new Real-Debrid cards. Data used: a bar for each of the last 7, 14 or 31 days, with the total and the hoster most of it came from. Hoster limits: each hoster with a limit on the account, what is used against what is left, and whether it resets daily, weekly or monthly; amber from 80 per cent, red at the limit. Built from Real-Debrid's documentation; its days are taken in Paris time.
- **Mailpit, Real-Debrid and ReadMeABook are out of beta.** Each was confirmed by the person who asked for it, on their own instance (#28, #29, #19).

### Fixed

- **The blur came back over the bar on an iPad after a board switch (#27).** A board that was not loaded yet showed a spinner and no bar, and in the app installed on iPadOS 26 the system blur returned and stayed until the app was started again. The bar now stays on the page while the next board loads.
- **The weather chips lay over the temperature on a narrow card (#27).** They appeared by the width of the screen, and an iPad Pro held upright is as wide as a laptop. They now go by the width of the card: none, one or two, as many as fit.
- **The buttons of a hovered card covered its status dot and beta mark.** In a card with a header they now stand in it, beside the dot.

## 0.31.0 (2026-10-05)

### New

- **Today's daily note from nexlore.** A new nexlore card shows the daily note of one space and makes it from the space's template when it is missing, as a click on Today in nexlore does. The space is a setting of the card, and only spaces the token may write in are offered; without one the card makes nothing anywhere. A line goes into the note from the card, and the link opens it in nexlore. Needs a token with the level Write.
- **Availability over a week and a month.** App tiles and the status card can show the last 7 days, one bar per 6 hours, or the last 30 days, one bar per day. The bars are read from the outages, which nexdeck keeps for a year. A check knows since when it measures: the days before stay grey instead of green, and checks from before this version count from the update. Time in which nexdeck itself was not running cannot be measured and counts as up.
- **Actual Budget.** This month (what is left to budget, budgeted, spent, overspent categories), the accounts with their balances on and off budget, and the categories with what each has spent of its budget, the overspent first. Actual has no API of its own, so nexdeck reads it through [actual-http-api](https://github.com/jhonderson/actual-http-api), a second container next to Actual. Measured against Actual 26.10.0; marked beta. Nothing is ever written.

### Fixed

- **The compose file starts again without NEXDECK_DEMO.** It hands over an empty `NEXDECK_DEMO` when `.env` leaves the variable out, and the server stopped at start with a validation error. Every setting that is set but empty now counts as not set.
- **A bar is green only from 99.9 per cent.** At 99 a slice of a day stayed green with fourteen minutes down.

## 0.30.0 (2026-10-04)

### New

- **Mailpit (#28).** The mail Mailpit caught, on the board: unread and all mail, what came in and what was refused since it started, and the size of its database, amber while chaos is on; and the newest mail with sender and subject, unread ones highlighted, each opening in Mailpit, with Mailpit's own search as a filter. Works with Mailpit's login and a webroot. Reading never marks a mail as read. Measured against Mailpit 1.31.4; marked beta.
- **Real-Debrid (#29).** The days of premium left and when it ends, the fidelity points and the torrents running against their limit; the torrents with their progress and what holds them up; and the links unrestricted last. A refused address, as Real-Debrid often does for VPNs and data centres, is told apart from a wrong token. Built from Real-Debrid's documentation without an account; marked beta until it has been seen on one.

## 0.29.2 (2026-10-04)

### Fixed

- **The bar on an iPad (#27).** Installed on the Home Screen of iPadOS 26, the top of the page lies under a blur from the system, and the bar of glass sat in it. In the installed app the bars are now one solid colour, which the system leaves clear; in a browser tab they stay glass. Held upright, the bar ran past the right edge, cut off the account menu and let the page be dragged sideways: the search field kept the width of its placeholder. It now shrinks down to its icon, the pages scroll when there are too many, and the account shows only its picture below 1024 pixels.

## 0.29.1 (2026-10-02)

### New

- **nexlore.** The notes of nexlore on the board, through its API tokens (nexlore 0.4.0 or newer): an overview with the open tasks, those due today and overdue, the inbox and the notes in all; the tasks that are due, the overdue first, each linking to its note; and the notes changed last. With a token of the level Write a task is ticked off on the card and a line goes into the inbox; a read token gets neither button. Marked beta.

### Fixed

- **An app tile turned red for a service that was up.** Every reachability check of a round started in the same instant, up to sixteen at once, and a server in front of a service could break the TLS handshake off in that burst, round after round. The checks of a round now start a moment apart, a failure to connect is tried once more a second later before the tile turns red, and the dot says why a check failed, such as a broken-off handshake, a refused connection or an untrusted certificate, where it used to say only ConnectError.

## 0.29.0 (2026-10-02)

### New

- **Showcase mode.** One switch in the account menu replaces what would give your home away with made-up names that read like real ones: addresses, host names and your own domain, people and devices in what is playing, appointments and where they are, mail senders and subjects. A camera, an embedded page and a note are blurred. Made for screenshots in forums and issues.
- **The board as a picture.** Save board as picture puts the board at twice its size on a frame of colour with a small "made with nexdeck", with showcase mode on for the picture.
- **Six known colour themes.** Catppuccin, Nord, Dracula, Tokyo Night, Gruvbox and Rosé Pine, each tuned so text and states stay readable.
- **Cards drawn four ways.** Glass, flat, outline or with a neon edge, with corners and gaps of your choice, under System > Appearance.
- **Looks.** Seven ready-made looks set theme, cards and background in one click, and a look can be copied as text and pasted into another nexdeck.
- **Backgrounds that move.** A drifting aurora, a starry sky and one that follows the time of day.
- **Numbers roll and a card that is down glows.** Values count to each new reading and lines draw themselves in. A card that goes down glows red, and the room behind it turns a little red too.
- **Tabs and groups.** A tabs card holds several cards and shows one at a time; on a wall display it can turn the tabs itself. A group is a titled box of cards side by side that folds away to one row. Removing either brings its cards back to the page. Requested in issue #25.
- **New ways to draw.** The status page as wide strips of bars; in and out mirrored on one axis for routers, download clients and speed tests; the energy flow of evcc between solar, house, battery, grid and car; Tautulli's plays per day as squares; covers as a band that moves past, and the picture of what plays behind the card.
- **Maps.** Proxmox as a map of nodes with the machines and containers on each, and UniFi as a map of the network, each device hung on the one it is plugged into, with its clients. The UniFi map needs the Integration API key.
- **A wall display rests.** After a chosen time without a touch, a kiosk link shows a large clock with the date until the screen is touched again.
- **Qui, FileBrowser Quantum, Tracearr, NeutArr and nexsift.** Qui with its qBittorrent instances, FileBrowser Quantum with the storage of each source, Tracearr with streams and flagged accounts, NeutArr (the continuation of Huntarr) with what it hunted in each Arr app and when it looks next, and nexsift with the unread, the critical and the newest lines of its inbox. All five are marked beta.
- **CalDAV calendars.** The iCal connection now reads a CalDAV calendar too, with a user name and password, such as Nextcloud, Radicale or Baïkal.

### Fixed

- **Wall displays ignored the chosen look.** Kiosk links were drawn in nexdeck's own cyan whatever theme, accent or style sheet was set under Appearance. They now look like the board.
- **Dependencies.** PyJWT 2.15.0 and DOMPurify 3.4.16. Every pinned dependency has nothing open against it.

## 0.28.2 (2026-09-30)

### Fixed

- **PeaNUT: a refused sign-in now says why.** PeaNUT 6.0.0 turns away a password that is right on its API while its sign-in page takes it: one with a colon or with characters such as umlauts, and any password when PeaNUT sits behind a reverse proxy with HTTPS. The connection test and the card said only that the credentials were rejected. They now name the cause and the way around it: a password without those characters, PeaNUT's plain http address, or WEB_USERNAME and WEB_PASSWORD on the PeaNUT container. Without a user name the card asks for one. Reported in issue #26.
- **Ten advisories in PyJWT and two in the build tools.** PyJWT, which checks the sign-in tokens and OIDC answers, goes from 2.13.0 to 2.14.0; brace-expansion and fast-uri, used only while the interface is built, move to their fixed versions. Every pinned dependency again has nothing open against it.

## 0.28.0 (2026-09-29)

### New

- **Headings and dividers.** A new card under Basics splits a page into sections: a title across the page with a line, the title alone, or the line alone as a divider. It has no ground or frame of its own, so it reads as a break between cards and not as one more card. New, it takes the whole width and one row; it can be made narrower to stand over one column of cards. Alignment, text size and colour are set in the card's settings. Requested in issue #25.
- **Groups from Homepage and Homarr as sections.** The import asks whether the groups become sections on one page, each under a heading with its name, or a page each as before. Sections are the default, because both dashboards show their groups side by side on one screen. What stood above every group, such as the clock and the search, stays at the top without a heading. With a single group there is nothing to ask. Through the API a page per group is still what happens unless `arrangement` says `sections`.

### Fixed

- **Basic cards made by an import carried nexdeck's own symbol.** Notes, bookmarks and the other basic cards from an import or a board file showed the dashboard symbol in their header, where the same card added from the menu has none. They now come without one unless the file names a symbol.

## 0.27.0 (2026-09-28)

### New

- **nexbeat.** The music requests of nexbeat on the board: waiting, running and failed requests and what arrived this week; the library, artists and albums in Lidarr or nexcrate as nexbeat knows them; and the requests to approve, with their covers and buttons to approve and turn down. It reads through an API token from nexbeat 1.2.0 or newer, made under Profile > API tokens. A read-only token fills every card; the buttons need an administrator's token that may write, and the connection test says which kind of token it is. A user's token counts only that user's requests, and the card says so. When nexbeat approves a request but cannot hand it on to Lidarr or nexcrate, the button says that instead of a plain "Approved".

### Fixed

- **The link to nexbeat on the About page** pointed at an address that does not exist. It now goes to nexbeat's repository.

## 0.26.0 (2026-09-27)

### New

- **PatchMon.** The hosts PatchMon watches: an overview of how many need updates, with the security updates and updates waiting, the hosts up to date, offline, waiting for a reboot or not reported yet, also as a ring; the hosts themselves, those with security updates and those offline first; and the operating systems they run. Each card can be narrowed to one host group. One key of PatchMon's type API with the scope host: get reads all three; a GetHomepage key is refused by PatchMon, and the connection sheet says so. PatchMon answers only at the address in its CORS_ORIGIN, and a refusal for that reason is named as such. Requested in issue #24.
- **IMAP.** Any mailbox over IMAP: the unread mail in the folders picked, the latest mail with sender, subject and age, and every folder with its unread and all its mail. It reads counts and headers only, never the text of a mail, and opens folders read-only, so nothing is marked as read. TLS, STARTTLS or, on a trusted network, no encryption; a password is never sent over a connection that should have been encrypted and is not. User name and password or app password; OAuth2 is not supported, so Microsoft 365 is mostly out of reach. Requested in issue #22.

## 0.25.0 (2026-09-27)

### New

- **Spanish, French and Italian.** The interface, the cards, the texts the services report and the setup guides of every connection are in Spanish, French and Italian too. A language is chosen in the profile or in the top bar, and a browser that asks for one of them starts with it on the sign-in page. The "What's new" window is written in English and German only and shows English in every other language.
- **The two languages in the top bar are yours to choose.** The top bar keeps two language buttons, however many languages nexdeck speaks. Under Profile each account picks which two stand there; everybody starts with English and German, as before. The language in use is always one of the two: choosing another one in the profile puts it in place of the button that was not active, so the way back stays one press away. Where nobody is signed in, the buttons are English and the language of the browser, or German when nexdeck does not speak it. The sign-in page has the two buttons too. The server refuses a language code it does not know.
- **Minecraft.** Whether a Java or Bedrock server is up, how many play on it out of how many slots, its version, latency and message of the day, and who is online, as far as the server tells. No account is needed: the card asks what the game's own server list asks. A server that is off is shown as offline on the card, not as a broken card. When a server hides its players, the list says so instead of calling the server empty; Bedrock servers never name them. Bedrock 1.26 no longer answers the old ping by default, so both ways are asked at once.
- **OctoPrint.** The 3D printer's state with nozzle, bed and chamber temperatures, and the print job with its file, progress, time taken and time left. A printer that is switched off or not connected is a state on the card, not an error. A wrong key and a key whose user may not see the status are told apart and named.
- **rTorrent.** Every torrent with its state, progress, size and speed, an overview by state with the speed down and up, and the queue and speed cards of the other download clients, with pause and resume. It speaks XML-RPC straight to rTorrent or through ruTorrent, and finds out which by itself. A tracker's complaint on a healthy torrent is not counted as an error, and a torrent being checked shows how far the check is.
- **FreshRSS.** What is unread, in how many feeds and categories, the newest unread or starred entries, and the unread count per feed or per category. It reads the Google Reader API with the API password, and says so when the API is switched off or the sign-in password was given instead.
- **Linkding.** How many bookmarks there are, with the unread, archived and shared ones and the tags, and the bookmarks saved last, optionally only the unread ones. Archived bookmarks are counted, although the API's main list leaves them out.
- **openmediavault.** The NAS with processor, memory, load, uptime, waiting updates and version, its file systems with how full they are and whether they are mounted, and its disks with their SMART state and temperature. A disk made up by a hypervisor is named as such instead of good or bad, and the disk card asks only every half hour, because reading SMART can wake sleeping disks. Three wrong passwords lock an account in openmediavault until an administrator resets it, so a refused password is tried again only every 15 minutes, and a changed one at once. Needs admin or a user in the group openmediavault-admin; the connection test says so for any other.

### Fixed

- **Upload speed read "Reachable" in German.** The speed card of the download clients labelled the upload "Up", and the FRITZ!Box connection card its two rates "Down" and "Up". The table translates those words as a service being up or down. They are "Download" and "Upload" now.
- **Four texts on the cards stayed English in German.** "just now" on the Home Assistant card, "Transcode" beside a stream on the Plex and Jellyfin cards, "published" on the n8n card and the note on the Nomad card that the token reads only one namespace. The check that holds every text on a card against the German table did not look at values or at the parts of a line joined with a dot, and the chips and rows of a card did not translate a value at all. Both do now.

## 0.24.0 (2026-09-27)

### New

- **Dockhand.** The Docker manager, read through its API across every environment it manages, those it reaches directly and those behind its Hawser agent. Five cards: an **overview** of running and unhealthy containers, stacks, environments, image updates, images, volumes and networks, all from one request; **environments** with whether each answers, how many of its containers run, and its processor and memory; **stacks** with their state and how many of their containers run; **containers** with their health; and **image updates**, the containers Dockhand found a newer image for. Every card but the environments can be narrowed to one environment. An environment Dockhand cannot reach is named as such, even though Dockhand answers its lists as if it were empty. An empty update list says whether Dockhand checks on a schedule or has simply not been asked. A token from Profile > API tokens, or none when Dockhand's sign-in is off. Requested in issue #21.
- **Kubernetes.** A cluster read-only through a service account token: an overview of the pods running, the nodes and workloads ready, the pods in trouble and the load; the **nodes** with whether each is ready, cordoned or under pressure; the **workloads** (deployments, stateful sets, daemon sets) with how many of their pods are ready; and the **pods in trouble**, read from their containers, because a pod that keeps crashing still calls itself running. A finished job is not a broken pod and a deployment scaled to zero is not unhealthy. The built-in role view does not reach nodes; the connection sheet names the one rule to add. Without metrics-server the load is left out, not shown as zero.
- **UrBackup.** Which machines are backed up in time and which are overdue, never backed up or have no folders chosen, and the backups running with how far they are, and those that finished. It signs in the way UrBackup's own interface does, so the password never leaves nexdeck, and renews a session that UrBackup let go of without saying so. A user without the right to see the status gets an empty list from UrBackup; the card says what is missing instead. A missing image backup counts only for a machine that has had one, unless the card is told to expect them.
- **Elasticsearch and OpenSearch.** One connection for either: the cluster's health with its nodes, indices, documents, size and the shards without a home; the indices, red and yellow first, then the largest, system indices on request; and the nodes with disk, heap and processor. Yellow on a single node never clears, because a replica has nowhere to go, and the card says so instead of standing there amber. A refusal names the privilege that is missing.
- **OpenWrt.** The router's memory, load, uptime, firmware and storage, its interfaces with their address, uptime and traffic, and the devices it gave an address to. It reads through the same interface LuCI uses, as root or as a login with read rights only. A lease handed out for good and one that ran out are told apart.
- **Homebox: value by place and older versions.** A new card shows what the things in each place, or under each tag, are worth, the largest first with each one's share. The inventory card can leave its total value out and write another currency after it. Homebox before 0.26 has no API keys; the connection signs in with the account instead, and its export is found at the address it had then.

### Fixed

- **Logos that exist only as a picture file show up.** The browser asks for every logo as a drawing (SVG), and some services have none in either collection, only a PNG: ReadMeABook and Dockhand among them. Their cards and tiles showed a grey box. The server now answers with the PNG when there is no SVG, and the logo picker lists those names too.

## 0.23.0 (2026-09-26)

### New

- **ReadMeABook.** The audiobook request and download engine, read through an administrator's API token. Three cards: an **overview** with what is downloading, all requests, what finished and failed in the last 30 days and the users, coloured by ReadMeABook's own health and with its reasons, such as downloads stuck for more than a day; **downloads** with how far each book is, the speed and the time left; and the **latest requests** with who asked and where each stands, a failed one in red with ReadMeABook's reason, optionally only the open ones. A new request and a book that reached the library are told as "a new media request" and "a download finished". A user's token is turned away by ReadMeABook from the figures the cards read, and the connection test says so and whose token it is. Needs ReadMeABook 1.2.0 or newer. Beta: seen against ReadMeABook 1.2.3, but a running download was never seen. Requested in issue #19.
- **A connection can be muted.** A bell stands next to every connection under Settings > Integrations. One click crosses it out, and from then on nothing about that connection is told anywhere: not in the bell at the top, not on Telegram, e-mail, ntfy, Gotify, Discord, Slack or Apprise, not as a browser push. That covers its outages and recoveries, a card that stopped working or had its credentials rejected, finished downloads, new requests and what its buttons did. The cards keep running and the connection keeps its settings; which events go to which channel is still chosen on the channel. An app tile that only links to the same service has its own check and is muted on the tile. Requested in issue #20.

## 0.22.0 (2026-09-26)

### New

- **Arcane.** The Docker manager, read and steered through its API with one key, across every environment it manages: the local one and those behind its agents. Five cards: an **overview** of running and unhealthy containers, projects, environments, image updates, images, volumes and networks; **environments**, each asked in turn, because Arcane still called an environment online for up to two minutes after its agent had stopped; **projects** with start, stop, redeploy and, when a newer image is waiting, update; **containers** with their health and start, stop and restart; and **image updates**, the containers Arcane found a newer image for, each with a button that pulls it and recreates the container. Every card but the environments can be narrowed to one environment. A scoped key is enough, and a refusal names the permission it lacks. A failed start is reported even though Arcane answers it with success and hides the error in the stream that follows. Requested in issue #18.

## 0.21.0 (2026-09-26)

### New

- **The About page names the whole nexapps family.** nexcrate, nexbeat and nextrmnl joined Nexview, nexmail and nexpulse in the family line, each with its one sentence.
- **nextrmnl.** The connection manager of the nexapps family, read through the read-only API keys nextrmnl 0.3.0 brings. Four cards: **Status** with live sessions, today's sessions and failures, the number of connections and a waiting update; **Live sessions**, who is connected where and since when; **Latest sessions** and how they ended, where a server answering with another host key turns the card red; and **Connections**, whether each port answers and how fast, or only those that do not. A key there opens no terminal, no file and no vault, and nextrmnl leaves the sender addresses out of what it hands over. A refused key says whether it is unknown or API keys are switched off in nextrmnl.

## 0.20.0 (2026-09-25)

### New

- **The dot of an app tile says why it is the colour it is.** Hovering it shows the answer time, the last error, "Not checked yet", or that the check is switched off. A grey dot used to say nothing at all.
- **YouTube subscriptions.** A card with the newest videos of the channels an account follows, for those who want their subscriptions rather than a hand-made list. YouTube hands no home feed to any API, so the card reads the account's subscriptions, the most active first, once a day through the Data API with a key on the YouTube connection, and the videos from the same free channel feeds as the Videos card, several at a time. The key travels in a request header, not in the address, so it never reaches the log. A handle is looked up on the channel page and costs no quota. Every refusal says what to do: subscriptions set to private, the daily quota used up, the API not switched on for the key's project, or a key YouTube does not take.
- **This machine.** A card for the machine nexdeck runs on, read from what the Linux kernel writes anyway: processor share between two looks, memory, swap, load, the warmest temperature sensor, uptime, and the file system nexdeck keeps its data on, which in Docker is a volume of the host. No agent and nothing to mount: measured in a container limited to 256 MB and one processor, /proc showed the host's memory, processors and uptime, because the limits live in the container's cgroup. Hovering a row shows what does not fit beside its bar, such as "5.7 GB of 7.6 GB".
- **One list of updates.** A card that gathers what has a newer version: the containers What's Up Docker and Cup list, Watchtower when its last run could not update everything (it updates by itself, so a run that worked is nothing to do), the newest release of up to ten GitHub projects, one from the last seven days standing out, and nexdeck itself. nexdeck is asked about only through the update check in System: with that switched off, the card shows what a check by hand found and sends nothing out. A source that fails becomes a line above the rows, and the others still show.
- **Status page.** A card that lists every card with a reachability check, on its own board or on every board its owner has: how each answered last and how fast, its row of availability bars and the share of the time it was up, what is down at the top. The share is rounded down, so 100 per cent means every check answered. It can show only what is down, and draw the availability of all services side by side as bars. Boards of other people never appear on it, because the card is read once for everyone who sees it.
- **Notices on the board.** The notice centre as a card, for a wall where nobody opens the bell: newest first, filtered by level or to the unread ones, with the number of unread ones on top. It shows the notices of the board's owner to everyone who can see the board, and says so in its description; it never marks one as read.
- **Public IP address.** A card with the address your connection has on the internet, asked of ipify (the address alone, IPv4 or IPv6 where there is one) or of ipwho.is (with provider and place). No account and no key. When the address changes, the card says so for an hour and keeps the one before. Each card remembers its own, so an IPv4 and an IPv6 card side by side do not take each other for a change. For a board that guests see, it can show the last block only.
- **Calendar entries show their time of day.** An appointment from an iCal feed carried only its day. It now shows its time as well, written the way the browser writes times, and a day lists its all-day entries first and then the rest by the clock. A time written in UTC, or with a zone the file names as Google Calendar does, is placed on the server's clock (the `TZ` of the container) one occurrence at a time, so a weekly meeting keeps its hour after the clocks change; a floating time, and a zone the server does not know, are taken as written. An appointment late in the evening in UTC now lands on the right day. A new switch, on by default, leaves out today's appointments once they have ended; one that is under way stays until its end.

### Fixed

- **A card without a check starts a fresh one.** The settings sheet stays in the background between cards and kept the check settings of the card opened before it: switching the check on for a card that had none took over the other card's kind, interval and TLS box. The same is why switching the check off and on again did not help in issue #17.
- **An app tile that came from the demo checks its address again.** The demo board makes its app tiles with their reachability checks switched off, because they point at example.com. Installations from before 0.17 kept those tiles when the demo was left, and the settings sheet sent the switched-off flag back on every save without showing it anywhere, so a demo tile edited into a real service stayed grey for good, with no answer and no bars. Saving a tile with **Check reachability** on now always switches its check on, and the update switches on the checks of app tiles that no longer point at example.com. Reported in issue #17.
- **A percentage row in a stats card keeps its bar.** Once five readings had come in, about two minutes after the card was added, a line took the bar's place, and with it went the colour that marks 75 and 90 per cent. A share is a bar again; rows that are not shares keep their line, and so does a percentage that is no share of anything: Docker and Portainer count every core as 100, so their 127 per cent is a quiet host and not a full red bar.
- **TrueNAS: a statistics subscription that TrueNAS ends is noticed at once.** For a key whose role may not read the statistics, TrueNAS takes the subscription and ends it a moment later with `notify_unsubscribed`. The system card waited five seconds for an event on every refresh; it now falls back to the load average straight away.

## 0.19.3 (2026-09-25)

### Fixed

- **A TCP or ping check on an app tile reaches the service when Target is left empty.** The check then takes the tile's link, and the link is a whole address such as `http://nas:7878`. TCP read `http://nas` as the name of the machine and ping tried to reach the whole address, so the dot stayed red for a service that was up. TCP now knocks at the host and port of the link, 80 or 443 when the link names none, and ping reaches the host; a ping check with `host:port` in Target pings the host. Checks already saved this way are right from their next run, without saving them again. Found while looking into issue #17.
- **The settings of an app tile show the reachability switch once.** It stood twice, once among the options and once in the box of the check, both for the same setting. The one in the box stays, with the kind of check under it. Seen in issue #17.

## 0.19.2 (2026-09-25)

### Fixed

- **Plex's Recently added card shows a series once, not once per episode.** Plex lists every new episode on its own, so thirty new episodes of one show were thirty times the same cover. A series is now one cover at the place of its newest episode. One new episode keeps its number and title under the cover, several are counted ("10 new episodes"). A series library is asked for more than the card shows, so the card still fills up. Jellyfin and Emby already showed a series once and now count its new episodes the same way. Reported in issue #16.
- **Covers in a card too low for them no longer lie over each other.** The rows of the cover grid were squeezed into the height of the card, so each row of covers covered the next. The rows keep the height of their covers now, and the card scrolls. This held for every cover card: Plex, Jellyfin, Emby and nexcrate. Reported in issue #16.

## 0.19.1 (2026-09-24)

### Fixed

- **Nexview's approval card is ready for Nexview with nexcrate.** When nexcrate does the fetching behind Nexview (Nexview 1.0.0, not released yet), Nexview leaves folder and profile empty on every request, because both belong to the version asked for, and it refuses the lists of folders and profiles. The card took that for a request without a target and showed no approve button on any row. It now reads from Nexview's dashboard tile whether Radarr and Sonarr or nexcrate do the fetching. With nexcrate it asks for no lists, approves without folder or profile, and shows the version a request asks for by its name. A Nexview that does not say, which is every Nexview up to now, behaves exactly as before.

## 0.19.0 (2026-09-24)

### New

- **NetBird.** The peers of a NetBird network, self-hosted or on NetBird Cloud, read with a personal access token. Two cards: **Peers**, one line each with its NetBird address, its system and when it was last seen, and **Status** with how many are connected. A peer whose login has expired is shown as such and first, not just as away: it stays cut off until somebody signs it in again, and nothing on its side says so. A service user with the plain User role is enough: it reads every peer, also with "regular users view blocked" on, as a fresh installation starts. Both cards ran against a live netbird-server 0.79.0 with two clients, so NetBird starts without the beta badge. Asked for in issue #13.
- **Pangolin.** The sites of the reverse proxy and what it serves from them, through Pangolin's Integration API, self-hosted or on Pangolin Cloud. Three cards: **Status** with sites online and offline, public and private resources and how many are unhealthy; **Sites**, online, offline, local or waiting for approval; and **Resources**, public ones with their address and health, private ones with their destination and offline when every site that carries them is. The key needs three permissions, one for each list, and a key missing one is told which, in Pangolin's own words. A self-hosted Pangolin runs the Integration API only with `enable_integration_api` in its config.yml, on port 3003, and the connection sheet says so. **Beta:** built from Pangolin's source (1.23), not yet run against a live one. Asked for in issue #14.
- **An identity provider can be changed.** Until now it could only be deleted and added again, which let go of every account linked to it. Each provider has a pencil now; the form takes its settings, an empty secret field keeps the secret, and a switch turns the provider off without removing it. A new short name is pointed out, because it changes the redirect URI to register at the provider. Asked for in issue #10.
- **Tautulli's Most watched card shows TV shows and music too.** It only ever read the movies. Boards that show titles keep showing movies. Reported in issue #15.

### Fixed

- **Sign-in through authentik without a signing key says what is wrong.** When no signing key is chosen for the provider, authentik signs with the client secret (HS256) and publishes an empty key set. nexdeck does not accept a token signed with the client secret, and it still does not, but the sign-in page and the log said only that the answer could not be verified, with "PyJWKSetError" as the reason. Both now say to choose a signing key for the provider in authentik. Reported in issue #11.
- **The lowest card can be resized in edit mode.** The edit bar floats over the foot of the page, and the page left less room below the board than the bar is high, so scrolled all the way down, the resize corner of the lowest card sat under the bar. Reported in issue #12.

## 0.18.0 (2026-09-22)

### New

- **SNMP: switches and network devices, whatever the vendor.** One connection per device, reading the standard MIBs only (IF-MIB with its 64-bit counters, SNMPv2-MIB, EtherLike, ENTITY, POWER-ETHERNET and LLDP), so a Cisco, an HP ProCurve, an Aruba CX, a Netgear, a TP-Link JetStream, a Zyxel, a D-Link, a MikroTik or a UniFi switch all answer the same cards. The vendor is recognised from sysObjectID and named, nothing vendor-specific is read. SNMPv3 with SHA and AES is the default and SNMPv2c is offered with the plain warning that its community and every answer travel unencrypted. **nexdeck never writes to a device: there is no SNMP SET anywhere in the adapter.** Five cards: the device with model, firmware and uptime; the ports with state, speed, duplex and their LLDP neighbours; the traffic of one port with its history, worked out from two counter readings; findings (uplink down, new errors on a port, links at 100 Mbit/s or in half duplex); and PoE with budget, consumption and the ports that deliver power. A device that reports no PoE says so instead of showing zero watts, and a port with only 32-bit counters says why it shows no rate rather than inventing one. The connection test names what is wrong: over SNMPv2c silence has three usual causes and all three are named, over SNMPv3 an unknown user and a wrong authentication password are said outright, and a device that only falls silent over a wrong encryption password is asked once more without encryption, so that can be said too. Searching the connections for Cisco, Netgear, TP-Link, Zyxel, HP or Aruba leads here. **Beta until somebody confirms it against a real switch:** it was built against recorded answers of eleven real devices from eight makers and a live Net-SNMP agent, which is not the same as a switch in a rack.
- **A connection sheet can carry a setup guide,** the way the notification channels do, and it shows only the fields that belong to what was chosen: an SNMPv3 user or a v2c community, never both at once.
- **Connections are found by the vendor behind a protocol.** An adapter may name the products it speaks to, and the search in Settings and in the widget library reads them.

## 0.17.0 (2026-09-22)

### Upgrading

- **The image starts uvicorn with `--no-proxy-headers` now, and there is a new variable, `NEXDECK_TRUSTED_PROXIES`.** Until 0.16.1 the image trusted `X-Forwarded-For` from anybody (`--forwarded-allow-ips "*"`). That was harmless for log lines, but the new sign-in on the home network must not rest on a header anyone can send. nexdeck now keeps the connection's own address first and reads the forwarding headers itself. Logs and the sign-in brake see the same addresses as before, and nothing has to change for an installation that does not use the home network sign-in. To use it behind a reverse proxy, name the proxy's address or network in `NEXDECK_TRUSTED_PROXIES`, comma separated; without it, a forwarded request is never signed in automatically. A compose file that overrides the image's command should drop `--proxy-headers` and `--forwarded-allow-ips` and use `--no-proxy-headers` as well.

### New

- **Signed in on the home network without a password.** For a wall tablet: an administrator names the home networks and one ordinary account, and a browser inside those networks is signed in on the sign-in page without typing anything. Only private ranges count, never loopback. The account cannot be an administrator, and the setting stays off while every account has to use a second factor. A session opened this way works only at home: carried outside it opens nothing, and from it no password, e-mail address, second factor, API token or kiosk link can be made. Signing out holds it off for twelve hours in that browser. The settings page shows what nexdeck makes of your own address and lists the latest sign-ins at home. System > Home network.
- **Boards choose their grid.** 12, 24 or 36 columns, so a card can be a little wider or narrower on a large screen. New boards start on 24; every existing board keeps its twelve. Changing the columns carries every page along: cards that stood side by side still do, and where fewer columns would put two cards on one cell, the lower one moves down. A board can also be drawn wide (2200 px) or across the whole screen, and its rows can grow or shrink until the page fits the window. Board settings > Look.
- **Arranging by the handful.** In edit mode, Shift, Ctrl or Cmd and a click take cards into a selection that moves together, by drag or arrow key. Close gaps moves every card up and never sideways. Undo and redo, from the edit bar or with Ctrl+Z and Ctrl+Shift+Z or Ctrl+Y. Each card has a menu with four sizes by name, and sends the card or the selection to another page of this board or of any board you may change.
- **Board templates.** Six ready-made boards: homelab overview, media, network, server rack, the nex family, and a wall display that fits the screen. A template asks for its connections as slots, and each slot takes any service that can fill it, such as Jellyfin, Plex or Emby for the media server. A slot left empty takes its cards along. The picker draws a sketch of the board as it will come out. Settings > Boards, and on every empty board.
- **Import from Homepage or Homarr.** Homepage's `services.yaml`, `bookmarks.yaml` and `widgets.yaml`, or Homarr's config JSON up to 0.15, pasted or picked as files. Groups and categories become pages, services with a widget nexdeck knows become a connection and a card, links become app tiles with their reachability check. You see a plan first, with every placeholder such as `{{HOMEPAGE_VAR_RADARR_KEY}}` asked for and everything without a counterpart named, and nothing is made before you confirm it. An address this installation already has a connection for is reused. Settings > Boards.
- **Colour themes.** Seven of nexdeck's own (Deep sea, Forest floor, Ember, Morning mist, Sandstone, Graphite, Plum), each for dark and light, and any other pasted in as JSON. Every text colour of the shipped themes clears 4.5:1 contrast; a pasted theme is told which colours fall short before it is saved. The operator's own style sheet still has the last word. System > Appearance.
- **nexcrate.** The library manager of the nexapps family, with eight cards: library, downloads, what is stuck (with nexcrate's own buttons), what comes next, what just arrived, why a wanted title is still missing, storage and findings. It is paired with a code, as nexbeat is: nexdeck asks nexcrate for a key, shows the code, and the key lands in the field once it is confirmed in nexcrate. Administrators only. Every card ran against a real nexcrate, so it starts without the beta badge.
- **GitHub: issues, pull requests and workflow runs.** Two new cards next to releases. Issues and pull requests come from GitHub's search with the exact count; pull requests say whether they are drafts or wait for a review. Workflow runs shows the latest run of every workflow, red ones first, leaving out runs on pull request branches. A connection with a personal access token is possible now, raising the limit from 60 to 5,000 requests an hour and reaching private repositories. Answers are kept with their ETag, and when the limit runs low the cards show what they have until it resets. Out of beta, run against the real API.
- **Notes are written on the card.** Whoever may change the board gets a pencil on a Notes card, or double-clicks it. The text is saved when the typing pauses, and a `- [ ]` list ticks with a touch, handy for a shopping list on the wall. Two tablets on one note do not overwrite each other: a save from an older starting point is refused and the card offers both texts.
- **TrueNAS shows CPU usage and the memory its services use.** The system card reads TrueNAS' realtime reporting as its dashboard does, and shows the ZFS cache on a chip of its own instead of counting it as used. Where that is not available, and over REST, the load average stays as before.

### Changed

- **Leaving demo mode takes the invented data along.** It asks first what would go, then removes the demo's connections, the cards that read them, boards that were nothing but the demo, and pages left empty. A real connection that was only tried in demo mode stays and goes back to real data.
- **Value cards draw a line under their number even without a metric,** from the number itself, never from a failed fetch.
- **List cards offer bars only where their rows have numbers.** 14 of 157 list cards can draw bars; on the others the switch changed nothing and is gone.
- **Frigate is out of beta,** confirmed against a real Frigate.
- **The connection sheet shows an adapter's description in the interface's language,** and searching the adapters finds it too.

### Fixed

- **A save right after another one is no longer refused as somebody else's change.** The page took its version from a copy of the board that still carried the version from when it was fetched.
- **The appearance page waits for the stored look** instead of drawing its empty starting form, from which a save would have cleared the look.
- **A connection deleted while one of its cards is being read** no longer logs an error with a traceback.

## 0.16.1 (2026-09-21)

### Fixed

- **TrueNAS: the old REST API is no longer used where TrueNAS has deprecated it.** Over `http://` with a full administrator's key, and behind a reverse proxy that does not pass WebSockets on, nexdeck fell back to the REST API, and on TrueNAS 25.04 and later that still answers. Measured on 25.10.7: TrueNAS counts every call that signs in over REST and raises the alert "Deprecated REST API usage" with the count of the last 24 hours and the addresses they came from; eight calls from the cards read "8 times". TrueNAS 26 removes the API. The alert only goes away at no call at all, so nexdeck now looks at `/api/current` without the key first, once an hour: TrueNAS answered 400 there and 404 for a path that does not exist, and neither moved the count. Where the current API exists, nothing goes over REST and the card says what to change: `https://` for an `http://` address, the proxy for an `https://` one. Should something in front say 404 on TrueNAS' behalf, the version the REST API reports is the second line. A TrueNAS before 25.04 keeps its cards as they were; that such a version says 404 for `/api/current` is expected, not measured. Pointed out in pull request #9.

## 0.16.0 (2026-09-19)

### New

- **nexpulse.** The speed test tracker of the nexapps family, read through its API keys. Five cards: **Latest result**, download, upload, ping and jitter of the newest test, a running test live as it happens, and yellow when nexpulse finds the line below the plan set there; **History**, download and upload or ping idle and under load over 24 hours to 90 days, as a line or as bars, a failed test drawn as a gap; **Period summary**, average, median, lowest or highest over a period with the tests that failed or fell below the plan; **Recent tests**, failed ones red, those below the plan yellow; **Latency under load**, how much the ping grows while the line is busy, graded A+ to F on the steps the Waveform bufferbloat test uses. When the newest test failed, the latest result says its numbers are from the test before. A key that may also start tests adds a button to test now, on the card and for a button card, and it always names the source it tests with. What a key may do comes from nexpulse's `/api/v1/me` (0.1.1); a key that may only read gets no button, and the connection test says which of the two it is. nexpulse 0.1.0 cannot say: there the button is shown, a key that may only read is told so when it presses it, and the connection test asks for the update. nexdeck never sends a request to find something out that could start a test. Every card and the button ran against nexpulse 0.1.0 and 0.1.1, so the integration starts without the beta badge.

### Changed

- **A button pointed at an action that needs no target says so.** Its target list read "This connection offers nothing to pick here" in yellow, which looked like a fault; it now reads "Nothing to pick, it acts on the whole connection".

## 0.15.1 (2026-09-18)

### New

- **Frigate: a camera's latest picture, today's detections and a health card.** Asked for in issue #1. The camera card shows the latest picture of one camera, fetched through nexdeck every few seconds. Today counts what was detected since midnight, by kind, for one camera or all of them. Health stays empty while everything runs and names a camera that delivers no frames, frames dropped because detection cannot keep up, a detector slower than 100 ms a picture, and recordings above 90% of their disk. The detections card shows each detection's thumbnail. Pictures are fetched through the server by those two paths only, never by any other address of Frigate. Written against Frigate's API documentation, so Frigate stays beta.
- **The board says when demo mode is on.** Demo mode for everything, which the setup wizard's demo board switches on, shows invented data on every card, also for connections added later, while the connection test asks the real service. A green test beside cards with sample data sent one reporter looking for a bug in an adapter (issue #2). The board now carries a line while demo mode is on, with the way out for administrators, and a passed connection test turns yellow and says the cards still show invented data. Where `NEXDECK_DEMO` holds demo mode, the switch in the settings is locked and names the variable, because switching it off there changed nothing.
- **The row of small figures under a card wraps on a tall card.** From three rows up it takes a second line instead of scrolling sideways, where values sat out of sight. A smaller card keeps the sideways row: wrapping there printed the number, the title and the figures over each other on a phone.

### Fixed

- **Frigate lists its cameras on current versions.** Newer Frigate keeps the cameras under their own key in `/api/stats`, and the card still read the old layout: it showed "cameras" and "embeddings" as two cameras at 0 fps and missed the real one. Both layouts are read now. Reported as issue #1.
- **Frigate detections show how sure Frigate was.** Newer Frigate leaves `top_score` empty and keeps the number under `data`, so every detection read 0%. A detection without a number shows none. Reported as issue #1.
- **Nomad no longer shows healthy jobs as failed.** The job summary's Failed and Lost are a tally that never goes down, even after the allocations behind it are gone: a healthy OpenBao read three failed beside one running. The jobs and cluster cards now count allocations that failed or were lost, that Nomad still wants running and that nothing has replaced. Measured on the reporter's cluster, issue #2.
- **Radarr's upcoming card shows the next release.** It took the digital release whenever a film had one, so a film listed for its physical release in four days read as a digital release a month ago. It now shows the next of the three dates and names it: in cinemas, digital or physical. Reported as issue #8.
- **The setup wizard names the right place to switch demo mode off**, System > Integrations.

## 0.15.0 (2026-09-18)

### New

- **nexmail.** The mail client of the nexapps family, read through the API keys nexmail 0.17.0 brings. Two cards: **Unread mail**, the total in the inbox and one row per mailbox under it, where a mailbox whose mail server rejects the stored password is marked red, because its number is from before; **Latest mail**, sender and subject of the newest messages, unread ones in bold, and each row opens the message in nexmail. Both pick their mailboxes from the ones shared on the key, all of them by default. A key that may only read counts gets no list card: the library says so instead of adding one that could only show a hint. Every refusal of nexmail, a missing or revoked key, API keys switched off by the operator, a mailbox taken off the key, reads as what to do about it. Only reads; the text of a message never reaches nexdeck. Both cards ran against nexmail 0.17.0, so the integration starts without the beta badge.

## 0.14.2 (2026-09-18)

### Changed

- **TrueNAS is out of beta.** Every card was run against a TrueNAS SCALE 25.10.7, with a read-only administrator's key and a full one, over https and http.

### Fixed

- **One part of Unraid that cannot be read no longer empties every card.** The cards asked Unraid for the system, the metrics, the array, Docker and the VMs in one GraphQL query, and all five are non-null fields in Unraid's schema: an error in one of them, such as a switched-off VM service or a key without permission for Docker, nulls the whole answer, and every card of the connection showed the same error. Each part is now asked for on its own and each card reads only what it shows. A part that fails leaves a question mark where it belonged, and the connection test names what it could not read.

## 0.14.1 (2026-09-18)

### Fixed

- **TrueNAS works with a read-only administrator's key.** The cards read TrueNAS through its REST API, which is deprecated since 25.04, and on 25.10 it answers a Read-Only Administrator's key with 403 for everything, so the integration wanted a full administrator for three cards that only read. With an `https://` address nexdeck now speaks TrueNAS' current API, JSON-RPC over a WebSocket at `/api/current`, where that key reads the system, the pools and the alerts. Over `http://` it stays on the REST API, and when that refuses the key the message says to switch to https: TrueNAS revokes a key for good the moment it arrives over a plain WebSocket, so nexdeck never sends it there. A TrueNAS without the current API, before 25.04, is asked through the REST API as before. Tested against a TrueNAS 25.10.7. Reported as issue #4.
- **TrueNAS alerts show their day.** The alert list cut the first ten digits off a millisecond timestamp and showed `1788181994` where the date belonged.
- **Jellystat's most watched card shows titles again.** Jellystat 1.1.12 wants to know whether it is asked for films, shows or music and answered a call without that with HTTP 503. The card has a choice for it now; the default asks for all three and marks each row with its kind. Reported as issue #7.
- **The pfSense connection test no longer fails while the cards work.** It asked the REST API package for `/status/system/version`, which the package never had; the version sits at `/system/version`. Reported as issue #5.
- **The pfSense system card shows the temperature.** The package calls the field `temp_c`, and the card looked for `temp` and showed a question mark.

## 0.14.0 (2026-09-17)

### New

- **Nomad.** HashiCorp's orchestrator, the lighter answer to Kubernetes and the one homelab scheduler whose workloads nexdeck could not see: the Docker card looks at one engine, and Nomad hands its containers to whichever client has room. Three cards: **Jobs**, every job with its state and how many allocations run, the troubled ones first; **Nodes**, the clients with their state, whether one is draining, and how much of each is allocated; **Cluster**, the counts in one number. A job can be stopped from the card, and a service job's task group can be scaled up or down by one, which is what a GPU job that only runs when it is needed asks for. The count is read at the moment the button is pressed, not taken from the card, so scaling down from a group whose allocation has died does not ask Nomad for minus one. A cluster without ACLs needs no credentials; with them, an ACL token. Asked for as issue #2.
- **A node's load is what is allocated, and the card says so.** Nomad's server API has no live CPU or memory reading; that sits behind every client's own address, one request per node. The nodes card adds up what the allocations reserved instead, and where the token may read only one namespace it shows no share at all rather than one namespace's share of a node, which would be a number that looks right and is a fraction of the truth.

### Fixed

- **Frigate takes a user and a password.** Frigate answers on two ports: 5000 is the internal API that needs no account, and 8971 is the authenticated one, which is the port a reverse proxy in front of Frigate uses. The card only ever had an address, so an installation on 8971 got "the service rejected the credentials, check the API key or the password" and no field to put either in. It signs in at `/api/login` now and carries the token Frigate hands out, asks again once when a token is turned down, and where Frigate's own authentication is switched off it says that instead of blaming the password. A refused sign-in is remembered for a minute, because Frigate rate-limits failed logins per address and a board with three Frigate cards would otherwise lock the operator out of Frigate's own login page. Reported as issue #1.
- **The Frigate connection test counts what the cards count.** It had its own shorter list of names to skip and counted `detection_fps`, a number, as a camera, so it promised one camera more than the cards then showed.

## 0.13.0 (2026-09-12)

### Security

- **Apprise channels are for administrators only.** Apprise follows redirects in its own HTTP library, where no address check reaches, so a member's channel could ask what listens beside the server. Members no longer see the kind and cannot add or change one, and an Apprise channel a member set up earlier refuses to send. `localhost` and the names under it now count as loopback for members.
- **Uploads are served to a session or a kiosk display only.** The running number in their address made every picture of every account countable without signing in. They are cached privately now.
- **Addresses a member typed are checked on every redirect.** RSS cards and HTTP reachability checks follow redirects through the member rule, and the Wake-on-LAN card checks its host and its broadcast address.
- **Connections no longer share cookies.** The collector used one client for every connection, so a session one service had set went along with the next request to the same host: on What's Up Docker a wrong password got in. Only the connections that sign in with a cookie keep one, each for itself.
- **A kiosk token leaves the address after the first load.** The display keeps it itself, a reload of `/k` comes back in, and the page a kiosk link opens is sent with `Referrer-Policy: no-referrer`, so the token no longer lands in proxy logs. Displays that are already on the wall move over at their next load.
- **A revoked kiosk link or permission reaches open streams.** The board stream, the log stream and the video relay ask again at least every 25 seconds whether the viewer may still be there.
- **Refresh now asks a service at most once per five seconds for each card.** Presses inside that gap get the answer of the first one; before, whoever could act on a board could send the server at a service as fast as it answered.
- **The test button of a channel takes five presses per account in ten minutes.**
- **A restore refuses archive names like `avatars/..` before anything is replaced**, a Web Push subscription moves to another account only with the same keys, and a `secret.key` from before 07.09.2026 is narrowed to 0600 when it is read.

### Changed

- **`NEXDECK_URL_BASE` is gone.** It only ever moved the cookie paths; the interface never knew a sub path, so setting it left a page that did not load. An installation that set it runs under `/` again.
- **The public address is read in one place:** the address under Settings > Address, else `NEXDECK_PUBLIC_URL`. Web Push and the rescue link read only the environment variable, so an address set in the interface signed push messages as `mailto:admin@localhost`.
- **A fresh database starts at the newest schema** instead of running every migration over the tables it has just built.

### Fixed

- **A message on a live board closes by itself again.** Every card answer started its five seconds over.
- **The "what is new" window closes at once**, also with the server gone or the session expired.
- **A board file or an import with an unreadable layout is refused before the old cards are deleted**, and provisioning rolls back when a file fails halfway.
- **The problems card names a tile whose reachability check fails**, instead of a red tile next to "Everything is fine".
- **A backup leaves the chart history out**, as it always meant to; it named a table that does not exist.
- **The command bar keeps the keyboard inside while it is open**, and six fields that only a placeholder named carry a label for screen readers.
- **Testing a saved connection answers an unreadable key or a crash with a message**, not with a bare 500.
- **The Web Push key pair is made once**, also when two browsers switch Web Push on at the same moment.
- **Two routes answer 404 instead of 500 when a card's page is gone.**
- **A refused address reads as one sentence**, without a double space.

### The test bench

- **`backend/tools/ci_local.py` runs the CI set on your own machine**, read from the workflow itself: installs only with `--install`, the version check with `--tag`, and a condition it does not know stops it.

## 0.12.1 (2026-09-12)

### Fixed

- **The buttons on every card are flat again.** Refresh, link, settings and remove sat in a frame at 32 pixels instead of as flat 24 pixel icons. The same held for the close buttons of dialogs, the buttons in the notices and the board's toolbar in edit mode.
- **A password no longer runs under the button that shows it.** The field kept no room for the button, so a long password disappeared behind it.
- **Sizes, borders and colors written on single elements apply again, 90 elements in all.** Among them the sign-in buttons, the round wake button, the top bar and the phone's tab bar, which had borders at their edges, and the warning chip on the backups page, which was grey. nexdeck's own styles stood outside Tailwind's cascade layers, where a rule beats every utility on the same element; they now sit in a layer, and a test fails when a rule leaves it.

## 0.12.0 (2026-09-12)

### New

- **20 new integrations, each measured against a running instance before it was written.** All of them start out of beta: every card and every action was run against the service in throwaway containers, and the tests carry the answers that came back.
- **Backrest:** every backup plan with its last backup, how much it holds and why it failed, failed ones first, and how many plans are fine and when the last good backup ran. A backup can be started from the card.
- **Blocky:** whether blocking is on, the queries of the last 24 hours and the share blocked, with a button to pause blocking for five minutes, and the domains blocked most often.
- **BookOrbit:** the books being read with how far along they are, what came into the library last, and the number of books and authors.
- **Gatus:** every endpoint with its last response time and why its last check failed, down ones first and then those that failed within the last 20 checks, and how many endpoints are up and down.
- **Ghostfolio:** what the portfolio is worth with today's change and the change since the start, and every holding with how it moved today.
- **Homebox:** how many things the inventory holds and what they are worth, and the warranties that end soon or just ended.
- **Komodo:** every stack and deployment with its state and server, troubled ones first, and an overview of how many stacks and deployments run and how many servers answer. A stack can be restarted from the card, and the card waits for Komodo's own result.
- **NetAlertX:** new devices on the network with a button to mark each as known, the devices that went offline, and an overview of online, new and offline devices.
- **Netdata:** raised alerts on every node with the critical ones first, the load of each node with its state and worst alert, and an overview of raised and critical alerts.
- **Ollama:** the models loaded right now with the memory each one takes, the installed models with their size on disk, and a button that unloads a model.
- **Open WebUI:** who has an account and who waits for approval, how many were active in the last three minutes, and the models it offers with their connection.
- **PhotoPrism:** how many photos and videos the library holds and how many are in review, the latest additions, and a button that indexes the originals.
- **Pocket ID:** who signed in lately, how and from where, and an overview of users, administrators and disabled accounts.
- **Sportarr:** the monitored sports events of the next days, the ones that took place without a file, and how many leagues there are.
- **Tandoor Recipes:** the meal plan for today and the next days with the time of each meal, and the shopping list with a button to tick an entry off.
- **Tube Archivist:** the videos waiting in the download queue with a button that starts them, how far a running download is, the videos downloaded last, and how many videos and channels the archive holds.
- **Wallos:** the next payments of the active subscriptions with their price, and what falls due this month and next.
- **Watchtower:** how many containers the last update run updated and how many failed, and when it ran, with a button that starts the next run. Built for the maintained fork nickfedor/watchtower.
- **What's Up Docker:** which containers run an image with a newer version, the biggest step first and the containers WUD could not check after them, and how many updates are waiting. A container WUD has a Docker trigger for can be updated from the card, and WUD can be told to check again.
- **Zabbix:** open problems with the most severe first, their hosts and a button to acknowledge each, and an overview of open, high or worse and unacknowledged problems.

### Found while measuring

- **A fresh Backrest answers everyone.** Its configuration came back without any credentials until a user was added, and once a repository is added that configuration carries the repository password in plain text. A wrong password is answered with the same words as no password at all.
- **Backrest's dashboard knows that a backup failed, but not why.** The reason stands only in the backup's operation, so nexdeck asks for it for failed plans alone. A backup whose request nobody waits for any more still runs to its end.
- **Blocky's numbers exist only with statistics switched on.** `/api/stats` keeps a rolling 24 hours in memory and answers 503 "statistics are disabled" unless `statistics.enable: true` is set; a restart starts it from nothing.
- **Pausing Blocky answers with an empty 200.** `GET /api/blocking/disable?duration=5m` says nothing in its body, and POST gets 405, so the card asks for the blocking status afterwards to know it happened.
- **Blocky's API has no sign-in at all.** A made-up token gets the same answer as none, so whoever reaches Blocky's HTTP port may pause blocking.
- **BookOrbit has no API keys and allows five sign-ins a minute.** The sixth sign-in inside a minute got 429 Too Many Requests. The token lasts fifteen minutes, so the card keeps it and signs in again only when it runs out or is refused.
- **BookOrbit's own dashboard widgets lag behind.** Progress saved a second ago was on the continue-reading shelf at once and in the "currently reading" widget only two minutes later; the library overview and the yearly count are kept for five. The cards read the shelves.
- **Gatus hands out uptime without a password.** With basic authentication switched on, the list of statuses asked for it, while the raw uptimes, the raw response times and the configuration address answered anyone.
- **Gatus gives durations in nanoseconds and leaves an endpoint out until its first check.** A check can fail with status 200 when its response time condition does not hold, and after a restart an endpoint whose host did not resolve was missing from the list for more than ten seconds.
- **Ghostfolio's day change is wrong for a short while after an import.** Twenty seconds after three purchases were imported, yesterday's point still stood at the amount invested and "today" read +40.6%; thirty seconds later it read +1.25%. The card shows "?" while yesterday equals the investment, and a portfolio without a chart is not recorded as a zero.
- **Ghostfolio's percentages are a return on the amount invested.** A change of -0.21 on a portfolio worth 654.87 read -0.07%, because 300 had been invested. The card shows Ghostfolio's figure as it comes.
- **Ghostfolio has no API keys.** The security token of an account is exchanged for a JWT that lasts 180 days; a wrong token gets 403, a wrong JWT 401, and the admin endpoints answer 403 to an ordinary account.
- **Homebox's item list has no warranty field.** Items are entities in this version, and their summary leaves the warranty out; the CSV export has it for every item in one request, so the warranty card reads the export.
- **Homebox counts the total value two ways.** The statistics multiply by the quantity (four batteries at 5.00 counted 20.00); the totalPrice of the entity list covers only its page and ignores the quantity. The card takes the statistics.
- **Homebox 0.26.2 documents /v1/currency and answers 404.** The currency is on /v1/groups.
- **Komodo reports success before it has done anything.** A restart answered 200 with success at once, also for a user without permission on the stack; only the finished update a moment later said it had failed. nexdeck follows the update to its end and shows what it says.
- **Five wrong Komodo keys lock the address they came from.** The sixth request got 429 for 15 seconds, and so did the right key from the same address. A key without permissions sees empty lists rather than a refusal, and with the agent of a server gone every stack on it reads unknown rather than down.
- **Without an API_TOKEN line in app.conf, NetAlertX's token changes at every start.** NetAlertX draws one when it starts and writes it nowhere, so a card set up with it stops working after the next restart. Saving the settings once keeps it.
- **A NetAlertX device that goes offline while it is new still says New.** Its devStatus stays New, and only devPresentLastScan 0 tells that it was missing in the last scan, so the cards read that field.
- **NetAlertX gives its times without a time zone.** devFirstConnection and devLastConnection are in NetAlertX's own TIMEZONE setting, which the cards ask /settings/TIMEZONE for.
- **A container that restarts on a Docker network comes back to NetAlertX as a new device.** It gets a new MAC address, and its old entry stays behind as offline.
- **A Netdata child that stops streaming takes its alerts with it.** Within seconds the parent marks it stale, its health reads disabled and its raised alerts leave the list, so the node card shows it as Stale without a load and the overview counts only the nodes that report.
- **Netdata's `/api/v1/alarms` only sees the node it is asked on.** On a parent that is the parent alone; the cards use `/api/v3/alerts`, which answers for every node streaming to it.
- **Ollama has no unload call of its own.** A generate request without a prompt and with `keep_alive: 0` unloads the model; it answers `done_reason: "unload"` with 200 even for a model that was not loaded, and 404 only for one Ollama does not know.
- **A model loaded in Ollama takes more memory than its file.** `/api/ps` reports the memory in use: a model of 258 MB on disk took 364 MB loaded with a context of 4096.
- **Ollama has no sign-in at all.** A made-up bearer token gets 200 like none, so its port belongs inside the network.
- **Every request with an Open WebUI key marks its owner as active.** A card polling with an administrator's key would keep that administrator active for good, so the key's own user is left out of the active count and its row shows no time.
- **Open WebUI gives a made-up key and a user's key on an administrator's address the same 401.** Only the detail text tells them apart. API keys are off by default, and while they are off a key gets 403.
- **Open WebUI merges models of the same id across connections.** An OpenAI-compatible connection to the same Ollama added nothing to the model list until it was given a prefix.
- **PhotoPrism answers a wrong password with an empty library.** `/api/v1/config` gives 200 in public mode with every count at 0, so the adapter insists on user mode and calls anything else a refused password.
- **A PhotoPrism client access token cannot list photos.** It reads the counts and may index, but every photo search answers 400 "Unable to do that"; an app password of an account works.
- **PhotoPrism answers the index call only when indexing is over.** A second start meanwhile gets 500 "Already running", and no REST answer tells that an index runs.
- **Failed sign-ins leave no trace in Pocket ID's audit log.** A wrong login code, one of the wrong length and one used twice all get 401, and the log gains nothing; version 2.14 has no event for a failed attempt, so the card shows sign-ins only.
- **No Pocket ID API key can make another one.** Creating a key with an API key gets 403 api_key_auth_not_allowed. Without a browser, a login code from `pocket-id one-time-access-token <user>` exchanged at `/api/one-time-access-token/<code>` gives the session that makes a key. STATIC_API_KEY is the other way, and it adds an administrator called Static API User to the user list, which the card leaves out.
- **A Pocket ID key of a user who is not an administrator sees neither the users nor the audit log.** Both answer 403, so the cards need an administrator's key.
- **Sportarr's `wanted` counts the coming events too.** `/api/stats` said 56 where `/api/wanted/missing` listed 40: it counts every monitored event without a file, including those still to come, so the cards take the list's total instead.
- **A made-up Sportarr key gets the same 401 as none.** `/api/health` answers without any key and cannot tell a working key from a wrong one, so the connection test asks `/api/system/status`.
- **Tandoor's shopping list hands back what was already bought.** Entries ticked off within the user's recent days (at most 14) come back with checked: true, so the card leaves them out itself.
- **A Tandoor token with the scope read is refused when it ticks something off.** Reading works with read; ticking off answered 403 until the token had read write. A missing or made-up token gets 403 as well, not 401.
- **Starting Tube Archivist's downloads answers 200 even with nothing to download.** The task runs and does nothing, so the card offers the button only while something waits and no download runs.
- **A Bearer token counts as no token at Tube Archivist.** It wants `Authorization: Token`; `Bearer` gets the same 403 as none, a wrong token 403 "Invalid token.".
- **An empty Tube Archivist queue counts as null, not 0.** `/api/stats/download/` hands out `null` for every count until something waits.
- **Wallos takes its API key only as a request parameter.** In an X-API-Key header it answered "Missing parameters". The card sends the key in the body of a POST, so it never stands in an address or an access log.
- **Wallos answers a wrong API key with HTTP 200.** A missing and a made-up key both came back as 200 with success false; only the body tells.
- **Without exchange rates Wallos adds other currencies as if they were the main one.** 15.49 USD went into the September total as 15.49 EUR, with a note about the missing Fixer key. The card then shows "Not converted" and keeps that sum out of its history.
- **Watchtower forgets its last run when it restarts.** The status answered 204 without a body until the first run and again after every restart, and the history and the metrics started from zero. A check for updates does not count as a run.
- **Watchtower counts an image no registry has neither as failed nor as skipped.** Its digest lookup got 404, and the run still reported nothing failed.
- **What's Up Docker leaves a session cookie behind when an account signs in.** After one request with the administrator's user and password, the same client got in with no credentials, a made-up token and a wrong password, and a read-only token could start a check. nexdeck therefore takes only an API token, which sets no cookie.
- **What's Up Docker crashes when an update runs on a container that has none.** The trigger answered 500 "Cannot read properties of undefined", so the card offers the button only where WUD found an update and lists a Docker trigger for that container. An updated container comes back under a new id, and the old one is gone.
- **Zabbix answers a refused token with HTTP 200.** A missing or made-up token gets a JSON-RPC error "Not authorized." inside a 200, and `apiinfo.version` refuses any request that carries the token header.
- **Zabbix's `problem.get` includes suppressed problems unless told `suppressed: false`.** The problem view of Zabbix leaves them out. Suppressing takes effect a few seconds after the call, and an unsuppress sent in between is skipped without a word.
- **The plain Zabbix User role may acknowledge.** A user with read permission on a host group acknowledges its problems; closing one needs write permission, and an event the user may not see answers exactly like one that does not exist.

## 0.11.1 (2026-09-11)

### Fixed

- **Opening a wall display's link no longer locks you out of every other board.** The link leaves a kiosk cookie in the browser, and that cookie used to win over the signed-in account: every other board, its cards and its live updates answered "This kiosk token belongs to another board", and the app said only that the board could not be loaded. Now the account and the display each count for what they grant, and the higher of the two applies. A display without a sign-in still sees its own board and nothing else.
- **nexdeck no longer fills a Reolink device's sessions.** A Reolink hub lets only a few accounts in at once and keeps a session for an hour; after a few restarts it answered "too many users are signed in". Four ways of opening a session without closing it are gone: cards that started together each logged in on their own, the Test button and the dropdowns asked of the device never logged out, saving or deleting a connection dropped its session, and a renewed session kept the old one in place for its last minute.

## 0.11.0 (2026-09-11)

### New

- **A music player card for Plex, Jellyfin and Emby.** It plays the music library of the server in the browser: the newest albums, albums, artists, playlists, a search and the queue, with the cover filling the card and lending it its colour. Plays are not reported to the server, so nothing turns up in its history.
- **The music keeps playing from board to board.** When the card is out of sight, a floating bar takes over. Drag it into any corner or fold it into a round button with a progress ring, or put the player into the top bar instead. My settings > Music player.
- **Small cards open the library beside the board.** One button opens it as a sheet with the search inside. While nothing plays the card shows four covers or one, the newest albums or some picked at random; a cover opens its album, and the round button on it plays the album.
- **Playlists are edited on the server.** Make one from a track, an album or the whole queue, add and take out tracks, rename and delete. Smart playlists on Plex stay read-only.
- **Sound quality and volume per browser.** The original file, or converted to 320 or 128 kbit/s. When a track stalls again and again, the player steps down by itself and says so. Jellyfin and Emby also make instant mixes. There is no volume slider on an iPhone or iPad, where the buttons on the side decide.
- **Who may play is who may act.** Somebody who may only look sees the card without buttons, and a kiosk plays only when its link allows actions.
- **0.9.0 and 0.10.0 were never published on their own.** Everything listed under them arrives with this release.

### Found while measuring

- **Plex lists a device for every client identifier it sees,** even when nothing is reported, and that entry cannot be deleted through its API. nexdeck always sends the same identifier.
- **Converted sound comes without a length and without Range,** from Jellyfin and from Plex alike. Skipping into such a track starts the conversion again at that second.
- **Plex refuses HLS for music** on every platform it was asked with. Jellyfin hands it out, and Safari gets converted sound from Jellyfin that way.
- **Jellyfin renames a playlist only through the item itself;** its playlist route answers 400 to an API key. Adding a track that is already in a playlist adds it a second time, so nexdeck leaves those out.
- **Emby runs untested.** It shares Jellyfin's API, and the server it was measured against held no music.

## 0.10.0 (2026-09-11)

### New

- **Five new integrations, each measured against a running instance before it was written.** All five start out of beta: every card was run against the service in throwaway containers, wg-easy with a real WireGuard client connected to it.
- **RomM:** every platform with its number of games and its size, the games added last, and a library summary.
- **NetBox:** the devices that are not active, failed ones first, how full each prefix is by the IP addresses documented in it, and an inventory of devices, sites and addresses.
- **Dawarich:** the kilometres of this month and this year, when the last point came in, and the distance of every month so far. The card warns when no point has arrived for a day, which is where a phone that stopped sending shows up.
- **wger:** your weight with the change over the last 30 days, and the latest weigh-ins with the change from the one before.
- **wg-easy:** which WireGuard clients are connected, with their traffic or when they were last seen, and how many are connected at all.

### Found while measuring

- **ArchiveBox was left out.** Its stable release 0.7.4 has no REST API; only the pre-releases do, and their number changes almost daily.
- **RomM answers a token it does not know with 500, not 401,** and its statistics need no token at all. A library scan cannot be started over the REST API.
- **NetBox answers the secret half of a v2 token with "Invalid v1 token".** A v2 token only works whole, starting with `nbt_`. A prefix carries no utilisation, so the card counts the addresses inside it.
- **Dawarich's distances lag behind its points.** After an import the points were counted at once and the distance stayed at 0 km; the job that calculates it runs every hour.
- **wger answers its API key sent as a bearer token with 500.** It has to be sent as `Token`.
- **wg-easy 15 dropped the addresses of version 14,** and only its client list carries the handshakes and the traffic.

## 0.9.0 (2026-09-11)

### New

- **Six new integrations, each measured against a running instance before it was written.** All six start out of beta: every card was run against the service in throwaway containers, and the tests carry the answers that came back.
- **Vikunja:** open tasks that are overdue, due today or due in the next days across every project, with the time they are due, and a summary of overdue, due today and open. What counts as today follows a time zone field on the integration.
- **Kimai:** the running timer first with the time it has run, then this week's entries, and a summary of the hours booked this week and today. A running timer can be stopped from the card.
- **Grocy:** products that expired, are overdue or due soon, and what fell below its minimum stock, with a pantry summary.
- **Shlink:** short URLs with their visits, most visited or newest first, and which of them no longer redirect because their validity ended or their visits are used up. The summary counts visits, bots and visits that led nowhere.
- **Meilisearch:** every index with its documents, an index whose last indexing failed first with the reason, and a summary with the documents and the size of the database.
- **Linkwarden:** the links saved last with their collection and tags, pinned ones only if wanted, and how many links, collections, pinned links and tags there are.

### Fixed

- **The buttons on the rows of the n8n and Synology cards work again.** Publishing a workflow, or starting and stopping a container or a virtual machine on a Synology, was refused with "This card is not offering any action right now." The check that a card only runs what it offered recognised a row's buttons in one of the two shapes adapters hand them over in. Found while pressing the new Kimai stop button in a browser.

### Found while measuring

- **Vikunja 2 has no `/tasks/all` any more.** An API token asking there is told its token is invalid, although it is fine. The list of tasks is `/tasks`. A token also cannot read the user's own time zone, which is why the integration asks for one.
- **Grocy lists an expired product twice,** as expired and as overdue. The list card shows it once.
- **Shlink keeps a short URL that no longer redirects in its list** without saying so, and counts the visit that met the 404 as an orphan visit instead.
- **Meilisearch answers a key that lacks a right exactly like a wrong key,** and its default read-only admin key can read every other key. The field asks for a key of its own. A failed task stays in the task list after the index has recovered, so the cards judge an index by its latest task.
- **Kimai reads the times of its filters in the user's own time zone** and refuses a time with an offset, so the card takes the zone and the first day of the week from the user.

## 0.8.0 (2026-09-11)

### New

- **Eight new integrations, each measured against a running instance before it was written.** Like the six of 0.7.0, all of them start out of beta: every card was run against the service in throwaway containers, and the tests carry the answers that came back.
- **Gitea and Forgejo:** open issues or pull requests across your repositories, the latest Actions jobs with the red ones marked, from one repository or the ones that changed last, and a summary with the number of repositories.
- **CrowdSec:** the addresses and ranges this installation blocks, with the scenario and the time left, read with a bouncer key that may read decisions and nothing else.
- **Semaphore UI:** how every template last ended, red ones first, and how many are running.
- **Karakeep:** the latest saved links and notes, and a reading list of what is not archived yet.
- **Mealie:** the meal plan from today on, what is still on the shopping list, and a kitchen summary.
- **Kopia:** every snapshot source with its last good snapshot, a failed one first with the reason.
- **Duplicati:** every backup job with its last good backup, a failed one first with the reason, and which job is running or waiting.

### Changed

- **"Failed" reads "Fehlgeschlagen" in German.** It said "Fehlversuche", which fit failed sign-ins but not a failed backup or job.

### Found while measuring

- **Kopia does not show a failed snapshot where the sources are listed.** The source stays idle with its older good snapshot; only the task list says it failed, and the call that started the snapshot answered with success. The task list is kept in memory, so a restart of the server forgets the failure.
- **Duplicati keeps an old error after a good run.** A job that failed and then ran fine still carries the error next to its new backup, so a job counts as failed only while its error is newer. The server's error flag stays on for the same reason until the notification is dismissed.
- **Gitea and Forgejo no longer agree on their list of workflow runs.** The field names, the states and even the order differ. The list of jobs answered the same on both, so the cards read that. Forgejo also names itself with the Gitea version it forked from, which the connection test leaves out.
- **CrowdSec answers no decision at all with `null`** instead of an empty list, and without a filter its list includes the whole community blocklist. The cards ask for this installation's own decisions unless told otherwise.
- **Mealie lists a meal plan in the order it was entered,** not by date.

## 0.7.0 (2026-09-11)

### New

- **Six new integrations, each measured against a running instance before it was written.** All six start out of beta: every card was run against the service itself in throwaway containers, and the tests carry the answers that came back, not the documentation's.
- **Cup:** which container images have a newer version waiting, the biggest step first, with a button that makes Cup look again. Cup checks only at start unless it has a refresh interval, so the summary says when it last looked once that is more than a day ago.
- **Healthchecks:** cron jobs and background work, down and late ones first, and a summary of how many are up, late and down. The hosted healthchecks.io works as well, and the read-only key is enough.
- **ChangeDetection.io:** watched pages with the latest change and the ones that fail, changes nobody has looked at yet, and a button that checks every watch now.
- **Miniflux:** the newest unread entries, the feeds that fail to fetch with the reason, and a summary of unread and failing.
- **autobrr:** recent releases with the filter and what the download client said, and a summary of pushed releases and the filters switched on.
- **Firefly III:** net worth, balance, spent and earned for the month or the year, which subscriptions are paid and which are due, and how full each budget is.

### Found while measuring

- **Healthchecks closes the connection after every answer without saying so.** Over a kept-alive connection, four of twenty requests sent back to back failed with "server disconnected". The adapter asks for the connection to be closed, and then none did.
- **ChangeDetection.io's watch list lacks what its documentation promises.** Neither `paused` nor `notification_muted` is in the list of 0.60.4, so a paused watch reads as not checked yet.
- **Firefly III answers a missing token with its sign-in page** unless the request asks for JSON, and a subscription made through its API counts as neither paid nor unpaid until it is switched on.
- **Cup exits at start when a single registry answers 429.** Nothing nexdeck can change; the card then says Cup cannot be reached.
- **autobrr's statistics count since its first start.** The summary does not stay red over an error from weeks ago; it warns only when no filter is switched on.

## 0.6.2 (2026-09-10)

### Changed

- **A phone shows the board in the order it was arranged.** The phone and the tablet each kept a layout of their own, written once when a card was added and never again, so arranging a board on a monitor left both as they were. Measured on a board of 25 cards: 6 stood in the same place on the phone as on the monitor, one was 15 places off, and 19 were half the width of the screen, lists included. There is now one arrangement. From 700 pixels up the board is drawn as arranged, only narrower or wider, so a wall tablet shows what was set up at the desk. Below that the cards are stacked in reading order, row by row and left to right, at the full width; two cards that are small on the wide board and equally tall share a row.
- **On a phone, edit mode leaves the order alone.** A card cannot be dragged or resized there any more, and a note says that cards are arranged on a wider screen. Settings and removing work as before, and the arrow keys still move a card in the wide arrangement.
- **Layouts saved for the tablet and the phone are no longer used.** They stay in the database and in exported files, so an older version reading the same data still finds them, and nothing saves them any more.

### Fixed

- **The demo board comes with its arrangement again.** Setting up with the demo placed every card three columns by two, in the order it was made, instead of the arrangement the demo describes. The demo appended each place to the very lists the database session keeps as the stored value, so the new value compared equal to the old one and was never written: in the database of a fresh setup, the Media page had eleven cards and not one saved position. Boards set up with the demo before keep the arrangement they show now.

## 0.6.1 (2026-09-10)

### Fixed

- **Nexview covers show again on the approval card.** nexdeck's service worker answered every request that was not for its own API by fetching it itself, pictures from other addresses included, and that fetch failed where the page's own image would have been allowed. Measured against the built image: the same poster loaded with the worker blocked and failed with it active. Nexview is the first adapter to hand the browser a picture from somewhere else, every other one goes through nexdeck's own image proxy, which is why it had not shown before. The worker now leaves anything from another address to the browser. A test in the built arrangement loads a picture from a second origin on a page the worker controls, and it failed before the fix.

## 0.6.0 (2026-09-10)

### New

- **Approve Nexview requests from the board.** A new Nexview card, **Requests to approve**, lists what is waiting with its cover and who asked for it, and approves or turns it down with one press. When a request still needs a target folder or a quality profile, pressing Approve opens a sheet with the folders and profiles of that request's own instance: a film in 4K goes to a different Radarr than the same film in 1080p, so one list for all of them would be wrong for three of the four. Where Nexview cannot say which folders there are, the row has no Approve button rather than a button with an empty list.
- **The card follows what the key may do, not the account's role.** It asks Nexview's `/api/v1/me` first. An administrator with a read-only key carries `role: admin` and still cannot approve anything, and a card built on the role builds a button that always fails. With a key that may only read, the requests are listed without buttons and the card says why; the connection test says it at setup as well.
- **A card can ask for a choice before an action runs.** An action used to carry either fixed values from the card or one free-text field. Approving needs two picks at once, from lists that differ from row to row. An action may now carry several blanks, and a blank may be a pick list the card hands over with its answer, so the guard checks the pressed value against exactly the list that was on screen, the same way it checks every fixed parameter. A list of several never starts on its first entry: "nobody chose" must not turn into a folder a title then lands in.
- **The wall display asks the same question as the board.** Both now share one confirmation sheet. They carried the same one twice, and a press on the wall on an action with blanks would have gone out half empty and come back refused.
- **The approval card's buttons show without a hover.** Most lists keep their row buttons hidden until the pointer is over the row, so a restart button on every container does not clutter the card. A wall display with a touchscreen has no pointer, and on a card whose rows exist to be pressed the buttons would never have been seen. A card now says whether its row buttons should always show.

### Changed

- **`Action.ask` is `Action.asks` now, a list.** One adapter used the single blank, MeTube, and it has been moved over.

## 0.5.2 (2026-09-10)

### Fixed

- **The board of a fresh installation comes alive after five seconds where it used to take fourteen, and the cause was one client too many.** Every service logo a card shows is fetched by the server and kept on disk, and on a new installation nothing is kept yet: the demo board asks for eleven of them at once. The proxy built a fresh HTTP client for each, and building one costs about a second, because it builds a TLS context and reads the certificate bundle. That second is not spent waiting for the network. It is spent on the event loop, so nothing else in the server moves while it passes, and eleven of them in a row cost 11.35 seconds. Recorded in a real browser: the loop stood still for 15.6 of 20 seconds, the live stream needed 5.4 s before it was open, and the board answer that carries the first data of every card came back after 14.3 s. It comes back after 5.6 s now. What this looked like from a chair: a board full of cards that stayed empty, and a button card that led nowhere, because a card shows nothing until its first answer arrives and a button card carries where it leads in that answer.
- **A message no longer swallows the press meant for the button underneath it.** The message bubble sits in the bottom right corner for five seconds, and that is exactly where a settings sheet keeps its Save button. A press meant for Save landed on the message. On screen that is "I press Save and nothing happens", and the natural response is to press again, which does not help either. Nothing inside a message is there to be clicked except its own close button, so the bubble lets presses through now and the close button keeps its own.
- **A notification, a web push, a sign-in and the look for a newer version no longer stop the server for a second each.** The same client-per-call as above, in four quieter places. Somebody with a phone, a tablet and two browsers paid four seconds of a stopped server for one notification; the update check is the one an administrator presses by hand and then watches. All five places now keep one client for the life of the process, the way the reachability checks have since 07.09.2026, and a test counts the clients so it cannot come back.

## 0.5.1 (2026-09-09)

### Fixed

- **A setting made in a card no longer jumps back, and this time the cause was measured rather than guessed.** Two roads carry the same card into the browser: the stream pushes each answer as the server makes it, and every board request brings a snapshot of the whole board along. They arrive in whatever order the network feels like. Recorded in a real browser: saving a card sent the new answer over the stream 120 ms later, and a board request that had started 40 ms *before* the save answered 20 ms after that, carrying the state from before it. The older snapshot won. On a card the server reads every fifteen seconds nobody notices; on a clock, whose next fetch is an hour away, the old settings stay until the page is reloaded. An answer older than the one already on screen is now turned away, whichever road it came by.
- **A card's own answer cannot be overtaken by one already in flight.** Changing a widget's settings cancels its running fetch, but a cancel only takes effect at the next await, and between the adapter answering and the answer being published there is none. So a fetch made with the settings from before the save could still be put on the board. The collector now counts a widget's settings changes and throws away an answer that belongs to an older count.
- **A card whose settings changed at the wrong moment kept refreshing.** The check above answered the widget loop with "this widget is gone", which is how a deleted card stops its task, so the card would have sat unchanged until the next restart with nothing saying why. Found while testing the check itself.
- **A saved card keeps what was saved until the board really carries it.** It used to be released as soon as a board request came back, and a request already in flight comes back with what the server had before the save.

## 0.5.0 (2026-09-09)

### New

- **A card can bring its own history.** Every chart so far drew what nexdeck collected, which stops after 24 hours because that is how long the minute rows are kept. A card can now hand over a history of its own, with real timestamps, and have it drawn as a line or as bars. Speedtest Tracker is the first: **History**, over 24 hours, 7, 30 or 90 days, download, upload or both. The door this opens is the point: Prometheus, Proxmox's own statistics and Tautulli all keep more than a day.
- **A failed measurement is a gap.** The line breaks where a run failed instead of dipping to the floor, which would draw an outage that never happened. The scale starts at nought for the same reason: from the lowest reading, a three percent wobble looks like a cliff.
- **Proxmox VE, Speedtest Tracker and Immich leave beta**, all three confirmed against live instances.
- **MeTube, with a field you type an address into.** A card with a text field and a button: paste a video address, press, and MeTube fetches the file. Two more cards beside it, **Downloads** and **Download count**, with a button per row to remove an entry or try a failed one again. MeTube has no login of its own, so the connection asks for an address and nothing else.
- **A card may leave one blank for whoever is standing in front of it.** Every action in nexdeck is reachable only because the card put it in its last answer with exactly those parameters, and free text has no fixed value to compare. So the adapter declares the blank: which single parameter it is, and what may go in it. Everything else about the action still has to match what was offered, and the typed value is checked before any adapter sees it. An address gets the rule a member-supplied address gets everywhere else in nexdeck: http or https, a host, nothing that only answers to the server itself.
- **A row can hand its file to the browser.** MeTube fetches to the server, which is where the file then sits. A finished row now carries a save button beside its bin, and the bytes come through nexdeck rather than from a link to the service: across origins the browser ignores a download link and plays the video in a tab instead, and on a homelab where only nexdeck is published it could not reach the service at all. What may be asked for is the list the card last delivered, the same guard the actions have.

### Fixed

- **The bin button removed nothing and said it had.** MeTube keeps its lists under the address of a download, while the id it prints on the row is the video's own; asked to delete by that id it answers ok and does nothing. It got past the first round of tests because the fixtures carried no address at all, so the adapter fell back to the id and the wrong thing looked right.
- **A button said what it did in English.** Adapters answer in English, the way they write every label, and cards translate those by wording. The one sentence a button produces was the exception: "Removed." stood in English on a German board, in the one place the eye goes right after a press. A sentence the service itself wrote back stays as it came, which is right: that is MeTube speaking, not nexdeck.
- **A waiting row says so in our own words.** "Preparing" came straight from MeTube, and a word taken from a service is a word no translation file has.
- **The scan button was a grey box.** `refresh-cw`, the symbol on the "look for new files" button shipped in 0.4.0, was not in the set the frontend bundles, and the fallback for an unknown symbol is a grey square that looks like an icon which failed to load. A guard now walks every symbol an adapter puts on a button, not only the logo beside a card's title.
- **The history card pages, because the tracker ignores `per_page`.** Measured: 5 and 500 both answer with 25. Asking once would have shown the last 25 measurements and labelled them 90 days.
- **Which end of the list is the newest is asked, not assumed.** It is undocumented, and the tracker this was written against holds two results on one page, so it could not be measured. The card reads the first and the last page and compares the timestamps; walking the wrong way would draw the oldest measurements under the words "the last 7 days".

## 0.4.0 (2026-09-08)

### New

- **A card can be asked to draw itself differently.** Three drawings on top of the one an adapter picked: a list becomes **bars**, measured against its largest row; a card that knows what its slices are becomes a **ring**; and a card that records two numbers or more becomes a **chart** of both. The choice sits in the widget settings under View, next to the dial that was already there. 91 list cards, 63 cards with two metrics and 5 with slices offer one today, and no adapter had to be edited for the first two: the rule lives in `WidgetType`, the way the row tick boxes already did.
- **Plex's server load card can be a dial.** It carries four percentages, and a dial shows one, so the settings sheet asks which: Plex's CPU or memory, or the host's. The same three pieces the Synology system card has had since it learned the trick, plus a tick box per row, so the rows a dial does not show can be taken off the card instead of sitting under it unread.
- **Look for new files, from the card.** Plex, Jellyfin and Emby have a **Libraries** card: one row per library, and a button that asks the server to look for new files. On Plex the button sits on every row; on Jellyfin and Emby only on the card, because only reading everything works there. Jellyfin and Emby say in the same answer which library is being read and the card shows it, with a progress bar; Plex reports that nowhere but its activity list, so its rows stay quiet about it.
- **A button card can trigger an action.** The third thing it does, next to opening a board and opening an address: pick a connection, pick what it offers, pick what it acts on, all three from lists. A library is "section 7" on one server and an item id on the next, so nothing is typed, and a name written by hand would point at nothing the day it is renamed.
- **What a button may reach is declared by the adapter, not by the card.** Every other action in nexdeck is reachable only because the card that offers it put it in its last answer, which is the guard from 0.2.0; a button's answer comes from its own options, and those are written by whoever may edit the board. So adapters declare a short allowlist: three do, with one action between them. On a press the target is checked again against the list the service itself hands out, because a target that is not on it either never existed or is gone.
- **What works, measured against the three real servers.** Plex scans one section and says "Scanning Films" in its activity list two seconds later. Jellyfin and Emby answer 204 to `POST /Items/{id}/Refresh` on a library and then do nothing at all: the scan task does not run, `RefreshStatus` never moves, and `metadataRefreshMode=ValidationOnly` changes neither. Only `POST /Library/Refresh` runs there, and it reads everything. None of that is in the specification, which names all three calls without saying which has an effect. So the card offers per library only where per library works: a button labelled "Films" that quietly reads every library would be worse than no button.
- **The dangerous switches are never named.** `replaceAllMetadata` and `replaceAllImages` default to false on Jellyfin and Emby, and the call sends neither, so a scan looks for files and leaves what is there alone. Plex's `force=1` is its rewrite of the metadata and is not sent either. Two tests hold both, because the safe call and the destructive one are one query parameter apart.
- **The ring is declared, never guessed.** Only a fetch knows what its numbers are parts of, so only a fetch writes the slices. Pi-hole's card shows queries, blocked and clients, and blocked is already inside queries: adding the three would draw a whole that is nowhere in the world. A card that has not worked its slices out stays what it was.

### Fixed

- **A saved change jumped back to the old one.** Pick a look in a card's settings, save, and the card showed the new look for a moment and then the old one until the page was reloaded. `onSaved` sets a hold on the preview so the card keeps the new options until the server has fetched with them; a tick later the sheet refetches the widget, finds its draft options equal to the saved ones, and reports "nothing to preview any more", which cleared the hold. The card then fell back to the collector's last answer, which still had the old options. It had been that way for as long as the sheet has had a preview.
- **The connection picker on a button offered all twenty-eight connections**, though its own help text says "only connections that offer something a button may trigger" and twenty-five of them offer nothing. It names the three that declare an action now, built from the registry rather than written out, so it cannot go stale the day a fourth one does.
- **A demo connection said it had nothing to offer.** Its address is `demo.invalid`, so asking it for a list asked nothing, and the sheet drew the honest conclusion from an answer that was not one. Demo connections answer from their own invented data now, which is where the card's rows come from anyway.
- **Synology's virtual machines were measured against the wrong thing.** The memory of a guest was divided by what it was assigned instead of by the host's, so a healthy machine reported itself 102% full; a cap at 100 and a comment calling the overshoot "overhead" kept it looking deliberate. The processor load came out ten times too high on the list card and was left out of the single card entirely, on a docstring saying the API reports none. Both figures now match what the Virtual Machine Manager shows for the same guest, held against a live DSM.
- **The machine picker offered Docker containers.** Both Synology cards asked a field called `which` and got one merged list, so picking a container on the machine card answered "there is no machine called immich_postgres". Two questions, two lists; a card saved before the split keeps its choice.
- **A button's look waited for the server.** How a card is drawn is nothing a service knows, but `look` and `colour` came back from a fetch, so choosing "symbol only" changed nothing until the page was reloaded. The card reads its own options now, which is also what makes the choice visible while it is being made.
- **Proxmox answered with no node and looked healthy.** With Privilege Separation on, a token inherits nothing from its user, and `/nodes` is then HTTP 200 with an empty list: the summary read "0 / 0 guests, 0 nodes". It says what happened now, and names the permissions. The single-guest card no longer asks for the node list it never used.
- **A fresh Speedtest Tracker failed its connection test.** It asked `results/latest`, which an installation that has not measured yet does not have, and blamed the address for a 404. It asks the list and reads the status code, so an empty tracker tests green.
- **UniFi's switch card had no demo of its own.** It fell through to the console summary, so in demo mode a switch showed the network's numbers and an empty port list. Nothing threw, so nothing said so, and the demo board is where the screenshots on the project page come from.
- **The chart drew one line of however many it had.** It took the first metric and threw the rest away. UniFi's console measures WAN in and WAN out, the server has stored both since the day it was written, and the card drew one; putting two cards side by side to compare them gave each its own scale, so the comparison was wrong as well as awkward. Every line is drawn now, on one scale, with a legend that names them the way the card does.

### The test bench

- **79 tests for the drawings, the library scan and the action button**, each held against a mutation: twenty-eight mutations, twenty-eight caught, judged on the return code rather than on the word "failed" in the output. Six are about refusing to draw (bars of rows that carry "2.5 s", a ring whose slices are all nought); five are about refusing to destroy (a library id carrying a path, Plex's `force=1`, Jellyfin's `replaceAllMetadata`, an action no adapter declared, a target the service does not know). One mutation was itself broken and passed for the wrong reason: `[] or [x]` is `[x]`, so it changed nothing. It was written again.
- **A guard against a demo that answers with another card's data.** A `demo` is a chain of `if widget_kind == ...` with a fall-through at the end, so a kind added to `widgets` and forgotten in `demo` does not fail: it quietly returns whatever the last branch makes. The guard compares the shape of every demo against the others of the same adapter, and ignores two cards drawn by the same renderer, because two poster walls carry the same fields on purpose. It found UniFi's switch on its first run.
- **The loose-key guard learned what a widget kind is.** It reads any `'a.b'` string whose first part names a section of `en.json`, and `kind: 'plex.load'` is shaped exactly like one. The value of a `kind:` property is skipped now, and only that: a section-wide exception would have blinded it to every loose `plex.*` string there is. The skip has a floor of its own, so it cannot quietly become dead code, and the guard was measured against a real loose key afterwards.

## 0.3.0 (2026-09-08)

Four new cards, a place to look after the files you upload, and n8n.

### New

- **Button card.** One card, one button, and nothing typed by hand: it opens a board, a page of one, or an address, picked from a list rather than spelled out in a syntax. Three looks (symbol and name, symbol alone at twice the size, name alone) and a colour if you want one. The name on that colour is black or white by luminance rather than by guess, because on half the colours somebody might pick the other choice cannot be read.
- **Picture card.** One picture, or a list of them as a slideshow with an interval, a crop and captions. Upload a file or name an address; both go in the same list, and a picture already on the server can be taken out of the media rather than uploaded again.
- **The clock has a face with hands**, drawn as one SVG with no library, and a colour for the digits or the hands. The hands are read out of the formatted time rather than off the Date: a clock set to another zone would otherwise draw one time and print another underneath it.
- **One container, one guest.** Pick a single container or virtual machine and see everything the service reports about it. Docker, Portainer, Synology's Container Manager and its Virtual Machine Manager, and Proxmox all answer. Docker's network counters, block IO and process count come along, which the container lists have been throwing away since the start.
- **n8n.** Workflows with their state and a button to publish or take one back, the most recent runs with how long each took, and a summary with the failure rate of the window it read.
- **Media.** My settings > Media lists every file you have uploaded with its size, its date and what still shows it. Deleting one names the cards and boards that would show a placeholder afterwards, and the server refuses the delete without that word rather than trusting the screen to have asked. Uploading the same file twice is one file now.
- **Icons of your own.** The icon picker takes an upload, keeps them above the two collections, and can delete one again.
- **Boards are sorted by a handle**, the way a list on a phone is, rather than by two arrow buttons. The same handle answers the arrow keys, so the list can still be sorted without a mouse.

### Fixed

- **A dragged row lost its drag.** Sorting the board list moved one place and then went dead, downwards. Not a direction: reordering moves the handle's own node in the DOM, and a moved node loses the pointer capture, so from the second step on the events went to whatever sat under the cursor.
- **Looking for an update needed the daily check to be on.** The button was hidden behind the switch, and the address behind it refused while the switch was off, so the one person most likely to want to look now and then, the administrator who deliberately keeps a daily outbound call off, was the only one who could not. The switch still decides whether nexdeck asks by itself; the button asks once, because somebody pressed it. Opening the About page with the switch off still reaches nobody, and there is a test holding that now.
- **The DSM password stopped travelling in the address.** Synology's login sent it in the query part, where it lands in DSM's own access log and in the log of every reverse proxy in between. It goes in the body now, measured against DSM 7.4.1.
- **A card drawn as a dial is measured as one.** Two cards showing the same dial had different floors under them, and nothing on screen said why.
- **The Synology volume card offers its volumes in the dial view.** It filters its rows twice, and the list the settings sheet builds its boxes from was written down after the first pass, so in the dial view the sheet said the card had nothing to pick from.
- **Tautulli leaves beta**, confirmed against a live instance.

### The test bench

- **Two guards on the numbers in the README**: the badge at the top has to count the services that exist, and every service has to stand in the adapter document. That badge said 79 when there were 78 once already, and in a browser that is invisible.
- **The end-to-end test presses a button card**, drags a board row both ways and past the end of the list, and checks what a card does while the board is being arranged. All of it in a real browser, because jsdom has no layout and every one of those tests passes there whatever the code does.

## 0.2.0 (2026-09-07)

A deep read of the whole codebase, and then the repairs it found: 146 points,
worked through in fourteen blocks. Nine of them were holes somebody could have
walked through. Every fix was held against a mutation, and the ones that could
be measured against real hardware were.

### Security

- **A board named after a number reached another board.** A board's slug may be digits, and the lookup tried the slug before the number, so whoever called their board "7" was told they owned board 7: they could read the live data of every private board there, run its actions, move its cards onto their own and delete them.
- **An action on a card could be anything.** The server took the action name and its parameters as given, so a member with the "act" level on one board could send a container name that was never on any card and stop it. An action must now have stood in the card's last delivered data, with exactly those parameters.
- **The board import read the server's environment.** `${VAR}` is meant for the operator's own files under `data/boards/`. The same code served the import that every member may call, so a member could import a board whose connection carried `${NEXDECK_SECRET_KEY}` and read it straight back out of the connection list. An import over HTTP now expands nothing and creates no connections.
- **The machine's own metadata service was in reach.** A widget option is enough to name an address, and `169.254.169.254` hands out the credentials of the host. Every outbound client is now built by one factory with one rule about where not to go, and the rule hangs on the client, not on the call.
- **Uploads could run in nexdeck's own origin.** An SVG walked past a check that named three strings. Every uploaded file is now served with a sandbox of its own, and the policy covers the addresses under `/api/` as well: the icon proxy hands out SVG it fetched from a public collection, and that is a document that can run script.
- **Secrets stayed out of the log, the export and the archive** in the places they were still getting through.
- **The second factor counts on every way in.** The OIDC return path opened a session past a configured factor; a downgraded guest could still edit; an empty `sub` counted as an identity.
- **Password guessing was capped per address, and the address is not ours.** Behind a reverse proxy the client address is whatever a header says. Attempts are now counted per account as well.
- **The DSM password stopped travelling in the address.** Synology's login sent it in the query part, where it lands in DSM's own access log and in the log of every proxy in between. It goes in the body now. Measured against DSM 7.4.1.

### New

- **A way back in when the last administrator is locked out.** `NEXDECK_RESCUE=1` prints a one-time sign-in link, good for fifteen minutes, and does not start the server. To the terminal only, never to the log: a sign-in link in a log file is a sign-in link in every backup of that log file.
- **Running nexdeck, written down.** [docs/operating.md](docs/operating.md) covers the data volume, why the key file and the database belong together, backups, restoring, updating and the Docker socket. Seventeen settings that were documented nowhere are in the README, and a guard keeps that table in step with the code.
- **A board can be arranged without a mouse.** Arrow keys move the focused card, Shift resizes it, all three form factors follow, and the same save path runs as after a drag. Until now a board could be arranged with a mouse and by no other means.
- **While editing, the whole card is the handle.** A card whose face is a link or a strip of bars had nothing to take hold of but the padding at its rim.
- **A card is measured as what it is drawn as.** A card switched to a dial was still held to the floor of the view it declares, so two cards showing the same dial had different minimum sizes.
- **Old records are cleaned up on a schedule**, uploads nobody references are swept, and every limit has a number behind it that can be set.

### Fixed

- **A card could fall silent for good.** An unreadable secret, an adapter this build no longer has, or any unexpected failure ended the widget's refresh task, and the dead task was still held, so the error was never even printed: a blank card and an empty log.
- **A card that does not know a number says so.** Missing values were drawn as zero, which reads as "measured and fine". A card with nothing to divide by now says it does not know, and 54 places that computed a percentage got the same rule.
- **A board never belongs to nobody.** Deleting a user left their boards ownerless; the delete now asks what should become of them and either hands them over or removes them.
- **An import reads before it deletes.** Replacing a board used to throw the pages away and then look at the file.
- **A connection's number no longer haunts the cards that named it.** SQLite hands out deleted row numbers again, so a new connection inherited the cards of the old one.
- **A stale board layout is refused rather than silently overwritten** when two browsers arrange the same board.
- **A `/api/` address that does not exist answers JSON**, not the whole dashboard page with HTTP 200.
- **The interface can be read without guessing.** Six colour tokens were below the contrast the text on them needs, in both the dark and the light mode; dialogs held the focus for the first time; the phone reaches a board's pages, and the edit bar fits on it.

### Faster

- **The response cache forgets again**, has a ceiling, and three adapters stopped writing keys that could never be hit. A board with a Plex history card grew by a few hundred megabytes a day.
- **Home Assistant costs one query, not one per event.**
- **A board's sparklines are a sparkline again**: the history call handed out every point of twenty-four hours, of which the browser keeps eight percent.
- **A widget tick no longer repaints the whole board.**
- **Less goes over the wire**: answers are compressed, the service worker no longer precaches 1.45 MB of alphabets and a video library nobody has asked for yet.

### The test bench

- **Playwright measures the built frontend behind FastAPI**, which is what the image ships. The dev server sets no Content-Security-Policy, so everything the real policy blocks passes in front of it and fails behind it, silently.
- **Coverage is measured** on the run that happens anyway: 82.1% backend, 33.1% frontend, both with a floor that CI holds.
- **Three guards had no floor** and would have passed on an empty scan. One of them was looking for a pattern that no longer existed.

## 0.1.0 (2026-09-06)

### New

- **Live boards.** The server collects every service once and pushes changes to every open browser over Server-Sent Events. Sparklines from 24 hours of condensed history.
- **79 integrations.** Docker, Proxmox, Proxmox Backup Server, Portainer, Coolify, Synology DSM, Unraid, TrueNAS, Nextcloud, Syncthing, Pi-hole, AdGuard Home, Technitium, NextDNS, UniFi, MikroTik, FRITZ!Box, Traefik, Nginx Proxy Manager, OPNsense, pfSense, Tailscale, Headscale, Gluetun, authentik, Speedtest Tracker, Scrutiny, UPS through PeaNUT, Reolink, Plex, Jellyfin, Emby, Tautulli, Immich, Nexview, Seerr, Overseerr, Jellyseerr, Radarr, Sonarr, Lidarr, Readarr, Prowlarr, Bazarr, SABnzbd, NZBGet, qBittorrent, Transmission, Deluge, Home Assistant, Uptime Kuma, Beszel, Glances, Prometheus, Grafana, Gotify, ntfy, Audiobookshelf, Navidrome, Komga, Kavita, Calibre-Web, Tdarr, Unmanic, FileFlows, Maintainerr, Jellystat, Paperless-ngx, evcc, Frigate, Hacker News, YouTube, GitHub releases, share prices, Twitch, Wake-on-LAN. Plus clock, weather, RSS, JSON API, iCal, calendar, notes, bookmarks, iframe and app tiles.
- **Actions on the cards.** Restart containers, start VMs, pause downloads, approve requests, toggle Home Assistant entities. Destructive actions ask once; every action is logged.
- **Three screens.** Desktop, phone as an installable app with a bottom bar, and wall displays through kiosk links with page cycling and night dimming.
- **Users and sharing.** Administrators, users and guests; boards shared per user or per role with view, edit or act.
- **Reachability checks** for app tiles with uptime bars and outage notifications after a threshold.
- **Notifications** through Telegram, e-mail, Web Push, ntfy, Gotify, Discord, Slack and Apprise.
- **Boards as files.** Export and import as YAML; files in `data/boards/` provision boards; Docker labels `nexdeck.*` and `homepage.*` create tiles.
- **OpenID Connect** sign-in next to local accounts, personal API tokens, English and German interface.
- **Live preview while editing.** Widget settings and the board look show every change on the card before it is saved; closing the sheet discards it.
- **Free placement.** Cards stay where they are dropped, gaps allowed; a board option pushes them up instead.
- **Plex for operators.** Findings (updates, remote access, scans, load), server load with history, users and their devices, and the most watched titles of the week or month.
- **App tiles follow an integration.** Pick a connected service in a tile's settings: name and icon come as suggestions, the link and the reachability check take the service's address on every view. Change the address once, in the integration, and every tile follows.
- **Confirmed against live instances.** Plex, Jellyfin, Emby, Radarr, Sonarr, Lidarr, SABnzbd, Seerr, Synology DSM, UniFi Network, Reolink, Home Assistant, Nexview, Nginx Proxy Manager, authentik and ntfy have had every widget run against a real service and lost the beta mark; the other adapters keep it until someone confirms them.
- **Reolink cameras.** A Home Hub, an NVR or a single camera: the camera list with battery and what each one detects right now, findings (offline, low battery, storage), and one camera large as a self-renewing snapshot or as live video. The server relays the camera's HTTP-FLV stream with the session token and the browser plays it with Media Source Extensions; no transcoder, no extra service, no password in any address. H.264 streams only; a browser without Media Source Extensions falls back to snapshots. Confirmed at a Home Hub with seven cameras. Reolink devices allow only a few sessions, so nexdeck holds one per integration, logs out when it stops, and waits a minute after the device has refused a login for want of sessions.
- **Jellyfin and Emby for operators.** Findings (pending restart, failed or running tasks, scans, failed sign-ins, errors in the activity log, low disk space), users with their devices and the most played titles, read from the activity log; recently added as a poster grid, one tile per series. Neither API reports the server's own CPU or memory, so there is no load card for them.
- **Recently added with covers.** Plex shows the newest movies, series or albums as a poster grid; posters and stream thumbnails come through the server, so no service token ever appears in an image address.
- **Sign in with Plex.** The Plex integration gets its token from plex.tv through a PIN and offers the account's own server, local address first; no token to copy out of an XML page.
- **UniFi with an API key.** Network 9.0 consoles are read through the Integration API with a key from the console; no local account and no two-factor exception needed. Older controllers keep the account sign-in.
- **Fourteen more services, the ten that were missed most.** Bazarr closes the *arr chain; Overseerr and Jellyseerr stand under their own names next to Seerr; Immich counts pictures and the room they take; Traefik and Nginx Proxy Manager finally cover the reverse proxy, with the days a certificate has left; the UPS arrives through PeaNUT; OPNsense and pfSense answer for everyone who does not run Ubiquiti; Nextcloud reports users, files and free space; Scrutiny reads the state of the single disk, which is the only number that announces a failure before it happens; Tautulli brings the Plex numbers people already have; and Gotify and ntfy, which nexdeck could only write to, are now readable as well. Every one of them comes with demo data and its widgets, and every parser is proven against a recorded answer.
- **The media corner, eleven more.** Audiobookshelf and Navidrome for what is listened to, Komga, Kavita and Calibre-Web for what is read, Tdarr, Unmanic and FileFlows for what is converted in the background, Maintainerr for what the clean-up rules have collected, Jellystat for the numbers beside Jellyfin, and Frigate, the standard answer to video surveillance. Calibre-Web has no API and is read through the address of its own table view, which the card says out loud when a version moves it.
- **Network and access, seven more.** Tailscale and Headscale for the tunnel that is always up, Gluetun for the one a downloader hides behind, Technitium and NextDNS beside Pi-hole and AdGuard, MikroTik for everyone who does not run Ubiquiti, and authentik, which nexdeck could already sign people in with and can now be read the other way. Skipped for want of a documented API: WG-Easy, OpenWrt, Omada and Authelia.
- **The rest of the house, seven more.** Grafana says which alert rules are firing, Coolify what is deployed and what is building, Syncthing whether the folders are in sync, Proxmox Backup Server how full the datastores are and whether the jobs ran, Paperless-ngx what came into the inbox, the FRITZ!Box what the line is doing, and evcc where the power in the house goes. Skipped: Dockge, which speaks only over its socket, Komodo, whose state values the documentation does not spell out, and the ESPHome dashboard, whose REST endpoints are marked deprecated and undocumented in their own repository.
- **Content feeds, a corner of their own.** Hacker News, YouTube, GitHub releases, share prices and Twitch, under a new heading in the widget library. Only Twitch needs credentials, and those are an application at dev.twitch.tv rather than an account; everything else reads what those services hand out to anyone. Each one ships a ready-made set of sources, so a card says something before anything is typed, and an own list replaces it.
- **Wake-on-LAN.** One card, one button, one MAC address: the magic packet that wakes a machine, and, if it was given an address, whether the machine is answering yet. The broadcast only travels inside the network the container sits in, and the field says so, because that is what everyone gets wrong.
- **The bar reaches outside.** Ctrl+K still finds boards, cards and settings, and now hands a typed word on: to a search engine, or to a service that is already connected. A shortcut jumps straight there, so `!y cats` goes to YouTube. The targets are set once under Settings > System > Search, and the connected services can be taken over with one press.
- **A colour and a style sheet of your own.** Seven accent colours, or any colour typed in, applied to every account and both brightnesses. Underneath, a style sheet the operator writes, loaded on every page after everything nexdeck ships. It is checked before it is stored: @import would fetch a file from somewhere else, and a closed style tag would be a hole.

### Fixed

- **A board named after a number reached another board.** A board's slug may be digits, and the code that looks up the board a page or a widget belongs to tried the slug before the number. A user who called their board "7" was therefore asked about board 7 whenever the server checked who may touch a widget of it, and was told they owned it: they could read the live data of every private board, run its actions, move its cards onto their own board and delete them. The lookup by number is now its own path that never touches a slug, and a new board can no longer be called after a number.
- **The board import read the server's environment.** `${VAR}` in a connection's settings is meant for the operator's own files under `data/boards/`. The same code served `POST /api/v1/boards/import`, which every member may call, so a member could import a board whose connection carried `${NEXDECK_SECRET_KEY}` and read the value straight back out of the connection list. That key signs every session and unlocks every stored secret. An import over HTTP now expands nothing, creates no connections at all, and refuses a connection an administrator reserved.
- **An uploaded SVG could run as part of nexdeck.** The check named three strings, and `onbegin=`, `onmouseover=` and `onload =` with a space walked past all three. Uploads are served from nexdeck's own address, so a hit would have run with the session. The check is wider now, and every uploaded file is served with a sandbox of its own, so a miss is no longer a hole. Every answer the server sends, including the ones under `/api/`, now says not to guess its type.
- **Password guessing was capped per address, and the address is not ours.** Behind a reverse proxy the client address is whatever a header says, so a guesser sent a new one with each attempt. Attempts are now counted per account as well, which nobody can spoof, and signing in successfully no longer clears the counter of the address it came from.
- **The machine's own metadata service is out of reach.** A widget option is enough to name an address, and `169.254.169.254` hands out the credentials of the host. Everything else on the network stays reachable, because that is what the product is for.
- **A card could fall silent for good.** An unreadable secret or an adapter this build no longer has ended the widget's task, and because the dead task was still held its error was never even printed: a blank card and an empty log. Those two now put a readable message on the card and try again later. One connection whose secret cannot be read no longer stops every reachability check in the installation either.
- **Five open advisories in Starlette.** Among them one that poisons `request.url.path` and walks past path-based checks. FastAPI 0.121 capped Starlette below the fixed version, so both were lifted. Every pinned dependency, 51 Python and 615 npm packages, now has nothing open against it, and `backend/tools/audit_deps.py` checks that in one run.

### Faster

- **The response cache forgets again.** Nothing ever removed an entry, and three adapters put the current second into the address they asked for, so every fetch wrote a key that would never be looked up. A board with a Plex history card grew by a few hundred megabytes a day. Entries now expire out of the cache, the cache has a ceiling, and those three questions are rounded to their own cache window so the cache can actually hit.
- **Home Assistant costs one query, not one per event.** The listener's docstring promised "at most once per second each" and there was no throttle at all: every state change opened a database session on the event loop and loaded every widget of the integration. A house with a few hundred entities does that dozens of times a second. The map from entity to card is now read once, and a card is refreshed at most once a second whatever the house does.
- **The log follower writes in batches and stops when nobody looks.** One transaction per line, on the event loop, for as long as the container talks. And the function that stops a follower existed from the start with nobody calling it, so a log card opened once kept its stream until the server restarted.
- **A board's sparklines are a sparkline again.** The history call handed out every point of twenty-four hours for every metric, about a megabyte and a half on a full board, of which the browser keeps eight percent. It is thinned to what a sparkline can draw, and the call no longer fires one extra query per card to ask whether it has a check.
- **A widget tick no longer repaints the whole board.** The board and the kiosk page subscribed to the entire live store, so any update anywhere re-rendered every card, once or twice a second, forever on a wall display. Both now subscribe only to the parts they use, and the grid's three layouts are no longer rebuilt on every tick.
- **Two icons that answered 404 on every single board load.** The bookmarks card shipped with `book` and `activity`, which are drawn symbols and not logos any collection has. A drawn symbol is now drawn instead of fetched, whether or not it carries the prefix.
- **New cards are named in the language they were added in.** Picking "Fehlende Untertitel" in the library used to produce a card titled "Missing subtitles": the title is stored text, and only the English word reached the server. The service keeps its own name, and the rule against a doubled word still reads the English pair, so "UniFi Network" does not become "UniFi Network Netzwerk".
- **Profile pictures.** Every account can upload one under My settings > Profile; it stands in the bar, in the account menu and in the list of users. PNG, JPEG, GIF or WebP up to 2 MB, checked by its first bytes and never by its name. A new picture replaces the old file, deleting the account deletes it, and only signed-in browsers may fetch one.
- **The same bar on every page.** Unread notices, dark and light as two segments, the language, and the account behind its picture: one set of tools, in the board bar and on every other page. Dark and light say which of the two is on instead of showing what a click would do, and the language can be switched without going into the settings.
- **A mail server for the installation.** System > Mail server holds one SMTP server that nexdeck itself uses, with a test message that goes out before anyone depends on it. Notification channels keep their own servers; this one is for what has to leave the house before a sign-in, a forgotten password first of all. The password is stored encrypted and never travels back to the browser.
- **An address in every profile.** My settings > Profile takes an e-mail address, unique across accounts, so a password reset can end at exactly one of them. Nothing else is sent to it.
- **Administrators set passwords.** A password button on every account in System > Users, no old password needed; every session of that account ends with it. The way back in when someone has locked himself out.
- **Notifications rebuilt.** One row of services with their logos, the ways you have set up as tiles below, and the one you are working on opened underneath with a step-by-step guide beside the fields. A service can hold as many ways as you like. Saving and sending a test are one button, because a test says nothing about fields nobody kept. Channel fields and event names are translated by their English wording like the adapters, and a guard keeps a new one from slipping through in English.
- **Boards can be deleted** where they are listed, with a confirmation that names how many cards go with them. Every board opens to show its pages with the number of cards on each, and a page can be deleted there; a board keeps its last page.
- **Everyone's list holds their own boards.** An administrator may open every board in the house, which used to mean his list and his menu filled up with everybody else's. Now he sees what belongs to him and what was shared with him, and a switch above the list shows all of them when he actually wants that.
- **A tick decides what stands in the menu.** Boards without it keep their place in the list and their address; the menu at the top holds the ones worth switching to. The board being looked at is always in it, so it can still say where you are.
- **Connections can be locked for users.** A tick in the connection's settings, and only administrators build cards on it. Users neither see it in their list nor pick it in the library; what the administrator has already built with it keeps running on every board he shared.
- **The board list says whose board it is.** An administrator holds every board at the owner level, so the list used to label a colleague's board as his own. Now the owner's name stands next to the name, and the badge says "Administrator" where that is the reason he may act.
- **A guest with no board can still get out.** The "no board yet" screen had no bar and therefore no account menu: whoever landed there could not even sign out. It sits in the frame now, and it says what a guest is waiting for.
- **An About page.** What this installation is (version, boards, cards, connections), where the project lives (source, releases, issues, website, licence), the update check with a "check now" beside the answer it produced, and the thanks: the dashboards that came first, the icon collections, Open-Meteo, the notification services, and every library nexdeck stands on with its licence. Names and logos of the services belong to their projects, and the page says so.
- **Own settings apart from the system.** What belongs to a person (profile, boards, notification channels, API tokens) lives under My settings; what belongs to the installation (integrations, users, instance) lives under System, reached from the account menu. The connections stay readable for every signed-in account, because they answer the first question when a card turns red; changing them stays with the administrator, and the list of users is his alone. Old addresses under `/settings` still lead to the right page.
