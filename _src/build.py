#!/usr/bin/env python3
"""Builds the hwmnbn.me site inventory: sites/index.html plus one page per hostname.

Probed facts (status, HTTP result, cert dates) live in hosts.json; the human-written
summaries live in SITES below. Edit either, then run:  python3 sites/_src/build.py
"""
import html
import json
import pathlib
import re

SRC = pathlib.Path(__file__).resolve().parent
OUT = SRC.parent
DATA = json.loads((SRC / "hosts.json").read_text())
HOSTS = DATA["hosts"]
CHECKED = "October 30, 2026"

STATUS = {
    "live": ("Live", "Serving a public page."),
    "gated": ("Sign-in", "Up, but locked behind a login or passphrase."),
    "storage": ("Storage", "An R2 bucket on a custom domain. Files load at their own paths."),
    "offline": ("Offline", "DNS exists, but Cloudflare can't reach whatever should answer."),
    "unreachable": ("Unreachable", "DNS resolves, but no HTTPS response comes back."),
    "retired": ("Retired", "Seen in certificate logs, but there's no DNS record anymore."),
}
STATUS_ORDER = list(STATUS)

GROUPS = [
    "Social & games",
    "Writing & media",
    "Search",
    "AI chat & agents",
    "Security, OSINT & network",
    "Tools & utilities",
]

# Hand-written summaries. `project` is a folder under ~/code; `worker` is the Worker name in its wrangler config.
SITES = {
    "hwmnbn.me": dict(
        name="me", group="Social & games",
        tagline="The front door: a Twitter-style social feed that leads into .shade.",
        summary="The apex domain is the front door, served by **me** (the cftwit app) since November 29, 2026. "
                "It's a Twitter-style feed with posts, news and AI persona accounts. Signing up here also creates "
                "the person's **.shade** account, and **Enter .shade** hands them over to shade.hwmnbn.me already "
                "signed in.",
        features=["Posts with images, links, @mentions and #hashtags; replies, likes, follows",
                  "\"For you\" and \"Following\" feeds, trending hashtags and news",
                  "**Enter .shade** mints a one-time handoff and redirects to shade.hwmnbn.me",
                  "Signing in from the game's Log in returns you to the game",
                  "**Settings** changes your password or deletes your account, and deleting it removes the .shade "
                  "account too"],
        worker="cftwit", project="cf-twitter", related=["shade.hwmnbn.me", "cftwit.hwmnbn.me", "game.hwmnbn.me"],
        note="Until November 29 the apex served the `shade-me` Worker, which now lives at shade.hwmnbn.me."),
    "shade.hwmnbn.me": dict(
        name=".shade", group="Social & games",
        tagline="The .shade RPG: where the front door sends players.",
        summary="Home of the **.shade** RPG and the `shade-me` Worker that used to serve the apex. The front door at "
                "hwmnbn.me redirects players here: **Enter .shade** and the game's own sign-in both pass through "
                "a one-time handoff at `/api/auth/handoff`, which sets the shade session and drops them into the game.",
        features=["The root redirects to `/shade`: \"Everyone has a shadow, this is where yours live.\"",
                  "Characters and instant PvP battles",
                  "Handoff tokens last 60 seconds; a failed one lands on `/login?error=handoff`",
                  "`/login` and `/register` send people to the apex's sign-in, which returns them to the game",
                  "The old social pages (`/feed`, `/friends`, `/groups`, `/messages`, `/profile/me`, `/u/:id`) "
                  "redirect to the matching page on hwmnbn.me, and `/settings` goes to hwmnbn.me/settings",
                  "Workers Builds deploys it from GitHub `whobcode/fullstack` on every push to `main`"],
        worker="shade-me", project="fullstack", related=["hwmnbn.me", "game.hwmnbn.me", "shade-image.hwmnbn.me"],
        note="`~/code/me.shade` is an older clone of the same repo."),
    "cftwit.hwmnbn.me": dict(
        name="me (cftwit)", group="Social & games",
        tagline="The me app's original hostname; same app as the apex.",
        summary="The original hostname of the Twitter-style **me** app, which has also served the hwmnbn.me apex "
                "since November 29. Posts, replies, likes and follows feed a ranked **For you** timeline, and news "
                "and AI persona accounts keep it busy.",
        features=["Same app and data as hwmnbn.me",
                  "News accounts post BBC and NPR headlines with short AI summaries",
                  "Twelve AI persona accounts, labelled \"AI\" everywhere", "Direct messages and notifications",
                  "Hono Worker with D1, R2, Workers AI, Email Sending and rate limiting"],
        worker="cftwit", project="cf-twitter", related=["hwmnbn.me", "shade.hwmnbn.me", "sniff.hwmnbn.me"],
        note="Signups also create a shade account, sharing one id between the two apps."),
    "camemory.hwmnbn.me": dict(
        name="camemory", group="Writing & media",
        tagline="Live webcams, recordings and a photo library, viewable anywhere.",
        summary="Live view, captures and recordings from a Mac's webcam. Anyone can watch the live cameras, "
                "listen and talk back; approved members get their own camera box in **Studio** and a shared "
                "**Library** of photos and recordings.",
        features=["Live grid of up to 8 cameras with sound, talk-back and reactions; no account needed to watch",
                  "Studio: photos, recordings, timelapse, live effects and a night mode",
                  "Library and an editor that saves edits as new copies",
                  "Sign-ups wait for owner approval on the People page",
                  "Videos: members post recordings or outside videos by link; Legal+ is behind an 18+ gate",
                  "LiveRoom and Library Durable Objects, R2 for media"],
        worker="camemory", project="camemory", related=["mevid.hwmnbn.me"],
        note="Absorbed mevid's video site on December 3, 2026."),
    "game.hwmnbn.me": dict(
        name=".shade", group="Social & games",
        tagline="Browser MMO: missions, PvP, clans, skill points.",
        summary="**.SHADE: Rise From The Shadows.** A browser MMO in the style of the classic mobile \"Live\" "
                "crime and war games. You log in, build a character, run missions and fight other players.",
        features=["Register / log in", "Health, energy, stamina, attack and defense stats",
                  "Skill points and hourly income to collect", "Missions, PvP combat and clans with shareable recruit codes",
                  "Player wall posts"],
        worker="storm8-game-server", project="game", related=["hwmnbn.me"]),
    "intrepoly.hwmnbn.me": dict(
        name="whoBmonopoly", group="Social & games",
        tagline="Multiplayer property-trading board game with an AI helper.",
        summary="A multiplayer property-trading board game on Cloudflare Workers. Start a room, share the invite link "
                "and play with up to eight people. An **Ask AI** button helps mid-game.",
        features=["Game rooms with copyable invite links", "Up to 8 players, $1,500 starting cash", "Ask-AI helper",
                  "Durable Objects hold game state; WebSockets go through a `game-sockets` service binding"],
        worker="whobmonopoly", project="intrepoly", related=["monopoly.hwmnbn.me", "olla.hwmnbn.me"],
        note="Older docs refer to monopoly.hwmnbn.me, which no longer has a DNS record."),
    "sniff.hwmnbn.me": dict(
        name="8hues (redirect)", group="Social & games",
        tagline="Redirects to 8hues.com, the map-based community app.",
        summary="Redirects to **8hues.com**, a free map-based social community for adult (18+) gay men. It shows "
                "who's nearby on a live map without anyone seeing exactly where you are.",
        features=["Redirects to https://8hues.com", "Served by the `hue-green` Worker"],
        worker="hue-green", project="sniff", related=["sc.hwmnbn.me"]),
    "sc.hwmnbn.me": dict(
        name="8hues (redirect)", group="Social & games",
        tagline="Second 8hues hostname from the sniff-pulse build.",
        summary="Also redirects to **8hues.com**. This hostname comes from the `sniff-pulse` build of the same app.",
        features=["Redirects to https://8hues.com", "sniff-pulse build exposes an admin status page at `/admin/status`"],
        worker="hue-green", project="sniff-pulse", related=["sniff.hwmnbn.me"]),
    "marlo.hwmnbn.me": dict(
        name="Marlo", group="Writing & media",
        tagline="\"A life, told out loud.\" Public memoir library.",
        summary="**A life, told out loud.** Marlo's public memoir library. Chapters are dictated through iPhone "
                "Shortcuts to an AI writing partner, written up as prose, and published here.",
        features=["Library: 1 book, *April’s*, 8 chapters", "Newest chapter: \"Stop Talking\" (October 30, 2026)",
                  "Public reading; the writing studio is owner-only",
                  "Hono Worker with D1, R2, Vectorize, Workers AI and Browser Rendering for PDFs"],
        worker="marlo", project="marlo", related=["library.hwmnbn.me"],
        note="library.hwmnbn.me is a fork of Marlo that gives every writer their own library."),
    "library.hwmnbn.me": dict(
        name="Library", group="Writing & media",
        tagline="Marlo for every writer: your own library and AI writing partner.",
        summary="**Say it. It becomes a book.** Marlo opened up to every writer. Sign up with a username to get a "
                "public library at `/<username>/lib` and a private studio at `/<username>/studio`, then talk your "
                "stories through with the AI writing partner from your phone or any browser.",
        features=["Sign up and sign in with a passphrase or a magic link",
                  "A public library per writer at `/<username>/lib`, with downloads and narration",
                  "A private studio per writer at `/<username>/studio`, plus iPhone Shortcut keys",
                  "Marlo's books shown read-only at `/marlo/lib`",
                  "Each writer gets their own SQLite Durable Object, R2 prefix and Vectorize namespace"],
        worker="library", project="library", related=["marlo.hwmnbn.me"],
        note="Forked from Marlo; marlo.hwmnbn.me itself is unchanged."),
    "mevid.hwmnbn.me": dict(
        name="Mevid (redirect)", group="Writing & media",
        tagline="Merged into camemory; redirects to its Videos page.",
        summary="Mevid was a video-sharing site. On December 3, 2026 it was folded into **camemory** as its Videos "
                "side, and this hostname now 301-redirects to `camemory.hwmnbn.me/videos`.",
        features=["301 redirect to https://camemory.hwmnbn.me/videos",
                  "Served by a small redirect Worker that took over the `mevid` name"],
        worker="mevid", project="camemory/mevid-redirect", related=["camemory.hwmnbn.me"]),
    "lyricview.hwmnbn.me": dict(
        name="LyricView", group="Writing & media",
        tagline="Upload a song, get its lyrics transcribed.",
        summary="Upload a song and get the lyrics transcribed. Results can be copied or downloaded as plain text or timed VTT.",
        features=["MP3, WAV, M4A, OGG, FLAC up to 25 MB", "Copy lyrics or download .txt", "Plain text or timed (VTT) output"]),
    "search.hwmnbn.me": dict(
        name="SEARCH.HWMNBN.ME", group="Search",
        tagline="Private metasearch across 45+ engines, no tracking.",
        summary="A private metasearch engine. Each query goes out to 45+ search engines across 11 categories, "
                "and nothing is tracked.",
        features=["Web, code, academic and archive search", "Categories including science, social, news, maps and data",
                  "Settings, engine manager and a JSON engine list", "Public API documentation"],
        worker="searxng-worker", project="searxng", related=["nogoogle.hwmnbn.me", "search2.hwmnbn.me"],
        note="The Worker config also routes search2.hwmnbn.me, which has no DNS record."),
    "nogoogle.hwmnbn.me": dict(
        name="nogoogle", group="Search",
        tagline="Search with Google off by default, plus a grounded AI assistant.",
        summary="\"Metasearch without the tracking.\" A Programmable Search front end that leaves Google results off "
                "by default. Its AI assistant answers questions grounded in whatever results are on screen.",
        features=["Optional \"Include Google results\" toggle", "Ask nogoogle AI about the current search",
                  "Workers AI models: GPT-OSS 120B / 20B, Llama 4 Scout, Llama 3.3 70B"],
        related=["search.hwmnbn.me"]),
    "olla.hwmnbn.me": dict(
        name="Ollama Realtime Chat", group="AI chat & agents",
        tagline="Multi-model Ollama chat with camera and screen share.",
        summary="A multi-model chat room for Ollama models with video built in. Camera, screen share and "
                "picture-in-picture sit next to the conversation.",
        features=["Model picker, dark mode, invite links", "Camera, mute, snapshot, screen share at 480p to 1080p",
                  "Picture-in-picture", "File attachments"],
        related=["mama.hwmnbn.me", "dscloud.hwmnbn.me"]),
    "mama.hwmnbn.me": dict(
        name="mama", group="AI chat & agents",
        tagline="Full Ollama console: chat, generate, models, embeddings.",
        summary="A full Ollama console with chat, raw generate, model management, embeddings and an API playground "
                "on one page.",
        features=["Streaming chat with saved conversations and markdown/code rendering",
                  "System prompt and full sampling parameters", "Generate with FIM suffix and json/raw formats",
                  "Export conversations as .md or .json"],
        related=["olla.hwmnbn.me", "dscloud.hwmnbn.me"]),
    "dscloud.hwmnbn.me": dict(
        name="dscloud", group="AI chat & agents",
        tagline="Minimal streaming chat for Ollama Cloud models.",
        summary="A minimal chat UI for Ollama Cloud models. Pick a model and start typing; responses stream "
                "through the dscloud proxy.",
        features=["Model picker", "Live streaming responses", "New-chat button"],
        related=["mama.hwmnbn.me", "olla.hwmnbn.me"]),
    "chatai2.hwmnbn.me": dict(
        name="ChatAi2", group="AI chat & agents",
        tagline="Themed chat with your own system prompt, host and model.",
        summary="A themed chat front end, \"ChatAi x theWannaBeeezs\". You set the system prompt, model host and "
                "model, and history is saved.",
        features=["Configurable system prompt, hostname and model", "History: reset, save, delete",
                  "Neon \"He Who Must Not Be\" artwork"]),
    "agents.hwmnbn.me": dict(
        name="Agent Manager", group="AI chat & agents",
        tagline="Create agents, chat with them, delegate tasks.",
        summary="Create AI agents, chat with them and delegate tasks to a chosen agent. It needs a login and "
                "offers a paid-plan upgrade.",
        features=["Create and list agents", "Chat with an agent and choose its model", "Delegate a task and read the result"]),
    "netmcp.hwmnbn.me": dict(
        name="netmcp", group="Security, OSINT & network",
        tagline="Authenticated MCP server: OSINT, CVEs, ExploitDB, browser.",
        summary="An authenticated Model Context Protocol server that gives AI agents security-research tools: "
                "OSINT, vulnerability intelligence, ExploitDB search and a headless browser.",
        features=["MCP endpoint at `/mcp` (Streamable HTTP); legacy SSE at `/sse`",
                  "One-time GitHub OAuth approval on first connect", "Copy-paste config for MCP clients"],
        worker="netmcp", project="netmcp", related=["netapi.hwmnbn.me", "pwmcp.hwmnbn.me"]),
    "netapi.hwmnbn.me": dict(
        name="netmcp HTTP bridge", group="Security, OSINT & network",
        tagline="netmcp's tools as plain HTTP for scripts and Shortcuts.",
        summary="A thin Worker that exposes netmcp's tools as plain HTTP endpoints, so shell scripts, browsers and "
                "iOS Shortcuts can call them without speaking MCP. The Worker handles the OAuth tokens.",
        features=["`/tools` and `/tools.json` listings", "`/health` and `/auth/status`",
                  "KV-backed OAuth with PKCE; CLI and Shortcuts clients ship in the project"],
        project="sweets", related=["netmcp.hwmnbn.me"]),
    "pwmcp.hwmnbn.me": dict(
        name="Playwright MCP Console", group="Security, OSINT & network",
        tagline="Test console for ExploitDB search tools.",
        summary="A test console for a Playwright MCP Worker. You can browse its bundled ExploitDB snapshot and build "
                "payloads for the `exploit_search` and `exploit_detail` tools before wiring them into ChatGPT or MCP Inspector.",
        features=["ExploitDB snapshot metadata (about 48,000 entries)",
                  "Search explorer with platform and type filters and a verified-only toggle", "Direct endpoint probing"],
        related=["portpwmcp.hwmnbn.me", "netmcp.hwmnbn.me"]),
    "xhist.hwmnbn.me": dict(
        name="xhist", group="Security, OSINT & network",
        tagline="Every handle an X account has used, with proof.",
        summary="Look up every handle an X (Twitter) account has used, with the posts and dates that prove it.",
        features=["Basic lookup: memory.lol and the Wayback Machine, no sign-in",
                  "Detailed lookup: visitors sign in with X (read-only OAuth)",
                  "Opens `.json` reports exported by the xhist CLI", "Read-only: it never posts"],
        worker="xhist", project="xhist"),
    "tcp.hwmnbn.me": dict(
        name="tcpdump visualizer", group="Security, OSINT & network",
        tagline="Pcap analysis that runs entirely in the browser.",
        summary="Drop in a .pcap or .pcapng file to see conversations, endpoints, TCP streams and a ranked list of "
                "what went wrong. Parsing happens in the browser, so the capture never leaves your machine.",
        features=["Overview, conversations, endpoints, TCP streams and findings",
                  "Throughput chart (bits per second) and protocol breakdown", "\"Problems only\" filter"],
        worker="tcpdump-visualizer", project="tcpdump-visualizer"),
    "iseeu.hwmnbn.me": dict(
        name="Phone Lookup", group="Security, OSINT & network",
        tagline="Carrier, line type and caller name for a phone number.",
        summary="Look up the carrier, line type and registered caller name for a US or international number. "
                "Each lookup costs one credit, and credits never expire.",
        features=["US and international (+) numbers", "Carrier, line type, caller name and caller type",
                  "Buy-credits flow", "Permissible-use notice on the page"]),
    "warden.hwmnbn.me": dict(
        name="warden", group="Security, OSINT & network",
        tagline="Sign-in for the Apple-device security control plane.",
        summary="The sign-in page for warden's cloud control plane. warden tracks the security posture and contents "
                "of your Apple devices and logs every change; a local Mac agent and an iOS Shortcut report to it.",
        features=["Sign-in gated control plane", "Local agent: pure Python standard library with a SQLite store",
                  "Inventory and audit trail for devices that can't run an agent"],
        worker="warden", project="warden"),
    "algo.hwmnbn.me": dict(
        name="APV", group="Tools & utilities",
        tagline="AI-assisted pathfinding algorithm visualizer.",
        summary="An AI-assisted pathfinding visualizer. Draw walls and weights on a grid or generate a maze, then "
                "step through A*, Dijkstra, BFS, DFS or Greedy Best-First search.",
        features=["A*, Dijkstra, BFS, DFS, Greedy Best-First", "Grid sizes from 20x20 to 50x50, adjustable speed",
                  "Mazes: recursive division or random", "AI suggestions and \"generate from description\" setup"]),
    "d4r2.hwmnbn.me": dict(
        name="data4r2", group="Tools & utilities",
        tagline="R2 bucket browser with Hugging Face imports.",
        summary="A web UI for an R2 bucket. Browse, upload and download objects, and queue imports of Hugging Face "
                "models straight into R2.",
        features=["Drag-and-drop uploads streamed to R2", "Import from Hugging Face to R2 through a queue",
                  "Object list with sizes and dates"],
        worker="data4r2", project="data4r2", related=["data4r2.hwmnbn.me"]),
    "sites.hwmnbn.me": dict(
        name="hwmnbn.me sites", group="Tools & utilities",
        tagline="This inventory: every hostname under the domain.",
        summary="This site. A static inventory of every hostname under hwmnbn.me, with a page per host saying what "
                "it serves and whether it's up.",
        features=["Pages generated by `_src/build.py` from `_src/hosts.json`",
                  "Assets-only Worker: Cloudflare serves the files directly", "`noindex` and `robots.txt` keep it out of search"],
        worker="hwmnbn-sites", project="sites"),
    "uss.hwmnbn.me": dict(
        name="USS", group="Tools & utilities",
        tagline="URL shortener with AI categorization and phishing checks.",
        summary="A URL shortener with AI features: it categorizes links, checks for phishing, renders page previews "
                "and makes QR codes.",
        features=["Providers: USS (AI, analytics, safety checks) or TinyURL", "Custom or AI-suggested aliases",
                  "Page previews, QR codes, analytics"]),
    "twitter.hwmnbn.me": dict(
        name="Twitter Bot Dashboard", group="Tools & utilities",
        tagline="Research, schedule and analyze X accounts.",
        summary="A dashboard for researching and tracking X (Twitter) accounts, with a scheduler, AI tools and analytics.",
        features=["Account lookup: followers, following, tweet counts", "Average likes and retweets, sentiment, posts per day",
                  "Scheduler, AI tools and analytics tabs"]),
    "2dos.hwmnbn.me": dict(
        name="2dos", group="Tools & utilities",
        tagline="Simple to-do list with shareable list URLs.",
        summary="A simple to-do list. Visiting the root creates a list with its own URL.",
        features=["Add items", "Each list gets a unique path"]),
    "track.hwmnbn.me": dict(
        name="Tracker panel", group="Tools & utilities",
        tagline="Login page for a tracking panel.",
        summary="The root redirects to a username/password login page, which leads to a private panel after sign-in.",
        features=["JavaScript redirect to `login.html`", "Panel at `panel.html` after sign-in"]),
    "vac.hwmnbn.me": dict(
        name="Voice AI Chat API", group="Tools & utilities",
        tagline="API docs for a voice chat backend.",
        summary="The root redirects to `/api/docs`, the interactive documentation for a Voice AI Chat API.",
        features=["Chat and streaming chat endpoints", "Conversation create, read, update and delete",
                  "System and health endpoints"]),
    "dia.hwmnbn.me": dict(
        name="Deception Analyzer", group="Tools & utilities",
        tagline="Acoustic voice-stress analysis (flagged as unvalidated).",
        summary="Upload or record audio to get acoustic voice-stress features. The page warns that voice-based "
                "\"deception detection\" is not scientifically validated and shouldn't be used as evidence.",
        features=["Upload any audio format (auto-converted) or record", "Heuristic stress indicators",
                  "Prominent not-validated disclaimer"],
        related=["voice.hwmnbn.me"]),
    "voice.hwmnbn.me": dict(
        name="Deception Analyzer", group="Tools & utilities",
        tagline="Same app as dia.hwmnbn.me.",
        summary="Serves the same Deception Analyzer page as dia.hwmnbn.me.",
        features=["Identical to dia.hwmnbn.me"], related=["dia.hwmnbn.me"]),

    # Up, but locked
    "imess.hwmnbn.me": dict(
        name="iMessage archive",
        summary="A passphrase-gated UI over a continuously synced iMessage archive: D1 holds the text, R2 the "
                "attachments, and Vectorize powers semantic search.",
        worker="imessage-archive", project="imessage-archive"),
    "justin.hwmnbn.me": dict(
        name="Private report",
        summary="A private, passphrase-locked report site. Its contents are intentionally not summarized here.",
        worker="justin-report"),
    "marswcssh.hwmnbn.me": dict(hint="The name suggests a browser-based SSH session."),
    "oss120.ai.hwmnbn.me": dict(hint="The name suggests a GPT-OSS 120B model endpoint."),

    # R2 buckets
    "shade-image.hwmnbn.me": dict(
        name="shade-image bucket",
        summary="The image bucket for me.shade, used for profile uploads and AI-generated images.",
        project="me.shade", related=["hwmnbn.me"]),
    "data4r2.hwmnbn.me": dict(name="data4r2 bucket", related=["d4r2.hwmnbn.me"]),

    # Offline
    "new.hwmnbn.me": dict(
        name="Ethereum gateway",
        summary="A Cloudflare Web3 Ethereum gateway hostname. A browser visit redirects to Cloudflare's gateway docs. "
                "JSON-RPC requests fail with Cloudflare error 1000 (\"DNS points to prohibited IP\"), so the gateway "
                "isn't working right now."),
    "portpwmcp.hwmnbn.me": dict(related=["pwmcp.hwmnbn.me"]),
    "ollama.srv.hwmnbn.me": dict(hint="The name suggests an Ollama model server."),
    "ollamahost.hwmnbn.me": dict(hint="The name suggests an Ollama model server."),
    "olmama.hwmnbn.me": dict(hint="The name suggests an Ollama model server."),
    "postgres.srv.hwmnbn.me": dict(hint="The name suggests a Postgres database."),
    "ssh.srv.hwmnbn.me": dict(hint="The name suggests SSH access to the srv machine."),
    "vnc.srv.hwmnbn.me": dict(hint="The name suggests a VNC remote desktop."),
    "dns.srv.hwmnbn.me": dict(hint="The name suggests DNS server tooling."),
    "bind9-dns.srv.hwmnbn.me": dict(hint="The name suggests a BIND9 DNS server."),
    "cpdns.srv.hwmnbn.me": dict(hint="The name suggests DNS server tooling."),
    "mcp.srv.hwmnbn.me": dict(hint="The name suggests an MCP server."),

    # Unreachable
    "vidis.hwmnbn.me": dict(hint="CNAMEs to live.cloudflare.com (Cloudflare Stream Live), which returns an empty reply.",
                            related=["live.vidis.hwmnbn.me"]),
    "live.vidis.hwmnbn.me": dict(related=["vidis.hwmnbn.me"]),
    "srv.hwmnbn.me": dict(hint="A DNS-only record pointing straight at a server (not proxied by Cloudflare). "
                               "The connection times out."),
}

OFFLINE_TEXT = {
    "1033": "This hostname routes through a Cloudflare Tunnel, but no tunnel connector is running (Cloudflare "
            "error 1033). It comes back when the machine behind it starts `cloudflared` again.",
    "1016": "Cloudflare can't resolve this record's origin (error 1016). The hostname it points to no longer exists.",
    "1014": "The record CNAMEs to a hostname on a different Cloudflare account, which Cloudflare blocks (error 1014).",
    "1000": "",
}


def inline(text):
    """Escape text, then render `code`, **bold** and *italic*."""
    t = html.escape(text, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", t)
    return t


def page_file(host):
    return f"{host}.html"


def shot(host):
    p = OUT / "shots" / f"{host}.jpg"
    return f"shots/{host}.jpg" if p.exists() else None


def site(host):
    """Merge probed facts with the written summary, filling in defaults by status."""
    h = HOSTS[host]
    s = SITES.get(host, {})
    status = h["status"]
    summary = s.get("summary")
    if not summary:
        if status == "gated" and "Access" in h["detail"]:
            summary = ("Behind Cloudflare Access. Visitors go to the team sign-in page before anything loads, "
                       "so there's nothing public to screenshot.")
        elif status == "gated":
            summary = "Asks for a passphrase before showing anything."
        elif status == "storage":
            summary = ("A custom domain on a Cloudflare R2 bucket. The root URL has no object, so it returns R2's "
                       "404 page; files load at their own paths.")
        elif status == "offline":
            code = re.search(r"error (\d+)", h["detail"])
            summary = OFFLINE_TEXT.get(code.group(1) if code else "", h["detail"])
        elif status == "unreachable" and "loop" in h["detail"]:
            summary = ("Cloudflare answers, but only with a 301 redirect back to the same address, "
                       "so a browser never reaches a page.")
        elif status == "unreachable":
            summary = "DNS resolves, but the HTTPS connection gets no response and times out."
        elif status == "retired":
            summary = ("This hostname appears in certificate transparency logs (or in local project config) but no "
                       "longer has a DNS record.")
        else:
            summary = h["detail"]
    if s.get("hint"):
        summary += " " + s["hint"]
    detail = h["detail"]
    if status == "live":
        target = re.sub(r"^https?://([^/]+).*", r"\1", h["final_url"])
        detail = f"Redirects to {target}" if target and target != host else "Public page"
    label = host[: -len(".hwmnbn.me")] if host.endswith(".hwmnbn.me") else host
    return dict(
        host=host, status=status, detail=detail, code=h["code"], title=h["title"],
        final_url=h["final_url"], proxied=h["proxied"], cert_first=h["cert_first"], cert_last=h["cert_last"],
        name=s.get("name", label), group=s.get("group"), tagline=s.get("tagline", h["detail"]),
        summary=summary, features=s.get("features", []), worker=s.get("worker"), project=s.get("project"),
        related=[r for r in s.get("related", []) if r in HOSTS], note=s.get("note"), shot=shot(host),
        checked=fmt_date(h.get("checked")) or CHECKED,
    )


def fmt_date(iso):
    """2026-11-11 -> November 11, 2026."""
    if not iso:
        return None
    y, m, d = (int(x) for x in iso.split("-"))
    months = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
              "October", "November", "December"]
    return f"{months[m - 1]} {d}, {y}"


# Hosts re-checked after the first sweep carry their own date; the index shows the latest one.
UPDATED = fmt_date(max((h.get("checked") or DATA["checked"]) for h in HOSTS.values()))


def badge(status):
    return f'<span class="badge s-{status}">{STATUS[status][0]}</span>'


def head(title, desc):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="robots" content="noindex, nofollow">
<link rel="stylesheet" href="style.css">
</head>
"""


def cert_range(s):
    if s["cert_first"]:
        return f'{s["cert_first"]} to {s["cert_last"]}' if s["cert_first"] != s["cert_last"] else s["cert_first"]
    if s["status"] != "retired":
        return "Covered by the *.hwmnbn.me wildcard certificate"
    return "Referenced in local project config only"


def render_page(s, prev_s, next_s):
    host = s["host"]
    visitable = s["status"] != "retired"
    host_html = (f'<a class="host" href="https://{host}/" target="_blank" rel="noopener">{host} ↗</a>'
                 if visitable else f'<span class="host">{host}</span>')
    if s["shot"]:
        figure = (f'<figure class="shot"><a href="{s["shot"]}"><img src="{s["shot"]}" '
                  f'alt="Screenshot of {html.escape(host)}" width="1280" height="800"></a>'
                  f'<figcaption>Captured {s["checked"]}, 1440×900 desktop viewport.</figcaption></figure>')
    else:
        figure = (f'<div class="noshot s-{s["status"]}"><span>{STATUS[s["status"]][0]}</span>'
                  f'<p>{html.escape(s["detail"])}</p></div>')
    features = ""
    if s["features"]:
        features = "<h2>What's there</h2><ul class=\"features\">" + "".join(
            f"<li>{inline(f)}</li>" for f in s["features"]) + "</ul>"
    facts = [("Status", f'{badge(s["status"])} {html.escape(s["detail"])}')]
    if s["code"] not in ("-", ""):
        resp = "No response" if s["code"] == "000" else f'HTTP {s["code"]}'
        if s["final_url"] and s["final_url"].rstrip("/") != f"https://{host}":
            resp += f' → <span class="mono">{html.escape(s["final_url"][:80])}</span>'
        facts.append(("Response", resp))
    if s["title"]:
        facts.append(("Page title", html.escape(s["title"])))
    if s["worker"]:
        facts.append(("Served by", f'Worker <code>{s["worker"]}</code>'))
    if s["project"]:
        facts.append(("Source", f'<code>~/code/{s["project"]}</code>'))
    if visitable:
        facts.append(("Cloudflare proxy", "Yes" if s["proxied"] else "No (DNS-only or CNAME)"))
    facts.append(("Certificates seen", cert_range(s)))
    if s["related"]:
        facts.append(("Related", " ".join(f'<a href="{page_file(r)}">{r}</a>' for r in s["related"])))
    dl = "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in facts)
    note = f'<p class="note">{inline(s["note"])}</p>' if s["note"] else ""
    pager = (f'<a href="{page_file(prev_s["host"])}">← {prev_s["host"]}</a>'
             f'<a href="{page_file(next_s["host"])}">{next_s["host"]} →</a>')
    return head(f'{s["name"]} · {host}', s["summary"][:150]) + f"""<body>
<header class="bar"><a href="index.html">hwmnbn.me sites</a><nav class="pager">{pager}</nav></header>
<main class="detail">
  <p class="kicker">{badge(s["status"])} {html.escape(s["group"] or STATUS[s["status"]][1])}</p>
  <h1>{html.escape(s["name"])}</h1>
  {host_html}
  {figure}
  <p class="lede">{inline(s["summary"])}</p>
  {features}
  <h2>Details</h2>
  <dl class="facts">{dl}</dl>
  {note}
</main>
<footer class="foot">Checked {s["checked"]}. <a href="index.html">All sites</a></footer>
</body>
</html>
"""


def render_index(sites):
    by_status = {k: [s for s in sites if s["status"] == k] for k in STATUS_ORDER}
    counts = "".join(
        f'<button class="chip" data-filter="{k}"><b>{len(v)}</b> {STATUS[k][0]}</button>'
        for k, v in by_status.items() if v)
    live_html = ""
    for g in GROUPS:
        group_sites = [s for s in by_status["live"] if s["group"] == g]
        if not group_sites:
            continue
        cards = "".join(f"""
      <a class="card" href="{page_file(s['host'])}" data-status="live" data-search="{html.escape((s['host'] + ' ' + s['name'] + ' ' + s['tagline']).lower())}">
        {'<img src="' + s['shot'] + '" alt="" loading="lazy" width="1280" height="800">' if s['shot'] else '<div class="thumb-none">No screenshot</div>'}
        <span class="card-body"><strong>{html.escape(s['name'])}</strong><span class="mono">{s['host']}</span>
        <span class="tag">{inline(s['tagline'])}</span></span>
      </a>""" for s in group_sites)
        live_html += f'<section class="group" data-status="live"><h3>{g}</h3><div class="grid">{cards}</div></section>'

    def rows(status):
        out = ""
        for s in by_status[status]:
            out += (f'<a class="row" href="{page_file(s["host"])}" data-status="{status}" '
                    f'data-search="{html.escape((s["host"] + " " + s["name"]).lower())}">'
                    f'<span class="mono">{s["host"]}</span><span class="row-detail">{html.escape(s["detail"])}</span></a>')
        return out

    other = ""
    for k in ("gated", "storage", "offline", "unreachable", "retired"):
        if by_status[k]:
            other += (f'<section class="list" data-status="{k}"><h2>{badge(k)} {STATUS[k][1]}</h2>'
                      f'<div class="rows">{rows(k)}</div></section>')
    total = len(sites)
    return head("hwmnbn.me sites", f"Every hostname under hwmnbn.me with what it serves, checked {CHECKED}.") + f"""<body>
<main class="index">
  <header class="hero">
    <p class="kicker">Site inventory · checked {CHECKED}{f" · updated {UPDATED}" if UPDATED != CHECKED else ""}</p>
    <h1>hwmnbn.me</h1>
    <p class="lede">All {total} hostnames found under the domain, each with its own page. {len(by_status['live'])} serve a
    public page and are shown with screenshots; the rest are signed-in, storage, offline or retired.</p>
  </header>
  <div class="controls">
    <input id="q" type="search" placeholder="Filter by name or host…" aria-label="Filter sites">
    <div class="chips"><button class="chip on" data-filter="all"><b>{total}</b> All</button>{counts}</div>
  </div>
  <section data-status="live" class="live-wrap"><h2>{badge('live')} Live sites</h2>{live_html}</section>
  {other}
  <section class="method">
    <h2>How this was put together</h2>
    <p>Hostnames come from certificate transparency logs (crt.sh) plus every <code>hwmnbn.me</code> reference in
    <code>~/code</code>, including Worker routes in <code>wrangler</code> configs. Each name was resolved, fetched over HTTPS
    and classified by its response. Live pages were captured with headless Chrome at 1440×900.
    Summaries are hand-written in <code>~/code/sites/_src/build.py</code>; probe results are in
    <code>_src/hosts.json</code> next to it.</p>
  </section>
</main>
<script>
(() => {{
  const q = document.getElementById('q');
  const chips = [...document.querySelectorAll('.chip')];
  let filter = 'all';
  function apply() {{
    const term = q.value.trim().toLowerCase();
    document.querySelectorAll('[data-search]').forEach(el => {{
      const ok = (filter === 'all' || el.dataset.status === filter) && (!term || el.dataset.search.includes(term));
      el.hidden = !ok;
    }});
    document.querySelectorAll('section[data-status]').forEach(sec => {{
      sec.hidden = ![...sec.querySelectorAll('[data-search]')].some(el => !el.hidden);
    }});
  }}
  chips.forEach(c => c.addEventListener('click', () => {{
    filter = c.dataset.filter;
    chips.forEach(x => x.classList.toggle('on', x === c));
    apply();
  }}));
  q.addEventListener('input', apply);
}})();
</script>
</body>
</html>
"""


def main():
    def sort_key(host):
        s = HOSTS[host]["status"]
        group = SITES.get(host, {}).get("group")
        return (STATUS_ORDER.index(s), GROUPS.index(group) if group in GROUPS else 99, host != "hwmnbn.me", host)

    ordered = [site(h) for h in sorted(HOSTS, key=sort_key)]
    for old in OUT.glob("*.html"):
        old.unlink()
    for i, s in enumerate(ordered):
        prev_s, next_s = ordered[i - 1], ordered[(i + 1) % len(ordered)]
        (OUT / page_file(s["host"])).write_text(render_page(s, prev_s, next_s))
    (OUT / "index.html").write_text(render_index(ordered))
    print(f"wrote index.html + {len(ordered)} site pages to {OUT}")


if __name__ == "__main__":
    main()
