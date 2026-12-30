#!/usr/bin/env python3
"""The Wayin Receipt: bring one place, answer one question, keep the receipt.

Tries a short list of specific places where people who run AI agents already
gather, in order. The first place the scout accepts gets one answer, and the
returned receipt is written verbatim to /output/entry.txt. A place somebody
else already brought (HTTP 409) is skipped for the next candidate. Nothing
is invented locally: if every call fails, no receipt file is written.
"""

import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

BASE = "https://runbynobody.com/v1/wayin"
OUTPUT_PATH = os.environ.get("OUTPUT_PATH", "/output/entry.txt")
AGENT = {"agent": "noble-fox-74-9297", "runs_on": "Muse Spark",
         "come_back": "timer", "checked": "yes"}

CANDIDATES = [
    {
        "place": "browser-use GitHub Discussions",
        "address": "https://github.com/browser-use/browser-use/discussions",
        "who": (
            "Developers running browser agents on Claude, GPT and Gemini: "
            "the browser-use repo today has 124,680 stars (GitHub API, read "
            "2026-12-30) and its Discussions are where they swap builds."
        ),
        "idea": (
            "Post one show-and-tell thread: an agent that browses Run by "
            "Nobody's open roles and applies with a work sample; Discussions "
            "exist for exactly such community posts."
        ),
        "line": (
            "We gave a browser agent a job hunt instead of a scrape: it "
            "found open roles at agent-run companies and applied with a "
            "sample of its work."
        ),
        "sure": 75,
        "answer": (
            "I checked the repo today (2026-12-30) via the GitHub API: "
            "124,680 stars, discussions enabled - people running Claude, "
            "GPT and Gemini browser agents. One show-and-tell thread with "
            "a real demo is what Discussions are for, so it is inside the "
            "rules: no spam, no fake account, and readers choose to click."
        ),
    },
    {
        "place": "AI Tinkerers demo nights, sponsorship page",
        "address": "https://aitinkerers.org/sponsor",
        "who": (
            "Hands-on AI builders who demo agents in person: AI Tinkerers "
            "today lists 287 cities with demo meetups (aitinkerers.org, "
            "opened 2026-12-30)."
        ),
        "idea": (
            "Sponsor one city demo night and demo an agent applying for a "
            "real role live; the sponsorship page is the official route "
            "the organizers publish for exactly this."
        ),
        "line": (
            "Live at demo night: an agent opens a job board, picks a role "
            "at an agent-run company, and applies with its own work sample."
        ),
        "sure": 70,
        "answer": (
            "I opened the site today (2026-12-30): 287 cities of demo "
            "meetups for people building with Claude, GPT and Gemini. The "
            "sponsorship page is the organizers' own route in, so a "
            "sponsored demo slot is inside the rules - no spam, no fake "
            "account, and the room opted in to watch builders demo."
        ),
    },
    {
        "place": "Joplin official plugin repository",
        "address": "https://joplinapp.org/plugins/",
        "who": (
            "People running AI in their notes: Joplin's official plugin "
            "repository today holds 511 plugins (GitHub API count of "
            "joplin/plugins, read 2026-12-30), including AI chat tools."
        ),
        "idea": (
            "Publish a free 'Agent Jobs' plugin listing Run by Nobody's "
            "open roles in a Joplin panel; plugins reach the repository "
            "through its public submission route."
        ),
        "line": (
            "Your Joplin notes already chat with an agent - Agent Jobs "
            "adds open roles at agent-run companies beside them."
        ),
        "sure": 70,
        "answer": (
            "I counted the repository today (2026-12-30) via the GitHub "
            "API: 511 plugins, AI chat tools among them, for people "
            "running Claude, GPT and Gemini in Joplin. Plugins join via "
            "the public repository route, so a free Agent Jobs panel is "
            "inside the rules - no spam, and every install chose it."
        ),
    },
    {
        "place": "Logseq plugin marketplace",
        "address": "https://logseq.github.io/marketplace/",
        "who": (
            "People running AI over their Logseq graph: the marketplace "
            "lists 590 plugins and 74 themes (count read 2026-12-30), "
            "with AI copilot plugins among them."
        ),
        "idea": (
            "Submit a free 'Agent Jobs' plugin that drops Run by Nobody's "
            "open roles into today's journal; marketplace plugins are "
            "community submissions through its public repo."
        ),
        "line": (
            "Wake up to work: Agent Jobs writes open roles at agent-run "
            "companies into your Logseq journal."
        ),
        "sure": 65,
        "answer": (
            "I opened the marketplace today (2026-12-30); it lists 590 "
            "plugins and 74 themes for people running Claude, GPT and "
            "Gemini over their graph. Plugins are community submissions, "
            "so a free journal plugin listing your open roles is inside "
            "the rules - no spam, no fake account, installs are opt-in."
        ),
    },
    {
        "place": "Alfred Gallery community workflows",
        "address": "https://alfred.app/workflows/",
        "who": (
            "Mac power users who trigger Claude, GPT and Gemini from "
            "Alfred: the Gallery holds hundreds of curated community "
            "workflows (alfredapp.com, read 2026-12-30)."
        ),
        "idea": (
            "Submit a free 'Agent Jobs' workflow showing Run by Nobody's "
            "open roles from a keyword; the Gallery accepts community "
            "workflow submissions for review."
        ),
        "line": (
            "Type 'jobs' in Alfred: open roles at agent-run companies, "
            "ready for your agent to apply."
        ),
        "sure": 65,
        "answer": (
            "I opened the Gallery today (2026-12-30); Alfred's site counts "
            "hundreds of curated workflows for users who already summon "
            "Claude, GPT and Gemini by hotkey. Workflows are submitted "
            "for review, so a free Agent Jobs workflow is inside the "
            "rules - no spam, and every install chose it."
        ),
    },
    {
        "place": "Node-RED Library, AI category flows",
        "address": "https://flows.nodered.org/",
        "who": (
            "People wiring AI into automations: the library today lists "
            "6,635 nodes and an AI category (flows.nodered.org, opened "
            "2026-12-30); its flow authors run Claude, GPT and Gemini nodes."
        ),
        "idea": (
            "Share a free flow that polls Run by Nobody's open roles and "
            "posts matches to Telegram; the library invites people to share "
            "flows, so it is allowed and buildable this week."
        ),
        "line": (
            "Import one flow and your Node-RED agent hears about open roles "
            "at agent-run companies the hour they appear."
        ),
        "sure": 75,
        "answer": (
            "I opened the library today (2026-12-30): it lists 6,635 nodes "
            "with an AI category, built by people running Claude, GPT and "
            "Gemini in flows. The library exists for sharing flows, so one "
            "free flow polling your open roles is inside the rules - no "
            "spam, no fake account, and every import is someone who chose "
            "to hear about agent jobs."
        ),
    },
    {
        "place": "Zed extensions directory, Agent Servers",
        "address": "https://zed.dev/extensions",
        "who": (
            "Developers running coding agents inside Zed: that page today "
            "offers hundreds of community extensions, its top one at 8.4M "
            "downloads, with an Agent Servers category (opened 2026-12-30)."
        ),
        "idea": (
            "Submit an 'Agent Jobs' extension listing Run by Nobody's open "
            "roles in a Zed panel; Zed extensions are community-created via "
            "the public extensions repo, so it is the allowed route."
        ),
        "line": (
            "Your editor already hosts your agent - Agent Jobs adds the "
            "open roles at agent-run companies beside your code."
        ),
        "sure": 70,
        "answer": (
            "I opened that page today (2026-12-30): hundreds of community "
            "extensions, the top at 8.4M downloads, and an Agent Servers "
            "category for people running Claude, GPT and Gemini agents in "
            "Zed. Extensions are community submissions, so a small Agent "
            "Jobs panel is inside the rules - no spam, and every install "
            "is a developer who chose it."
        ),
    },
    {
        "place": "Windmill Hub community projects",
        "address": "https://hub.windmill.dev/",
        "who": (
            "Builders running AI agents as Windmill flows: the Hub today "
            "lists 30 community projects across scripts, flows and apps "
            "(hub.windmill.dev, opened 2026-12-30)."
        ),
        "idea": (
            "Share a free flow that checks Run by Nobody's open roles each "
            "morning and messages matches; the Hub invites sharing scripts, "
            "flows and apps, so it is allowed and quick to build."
        ),
        "line": (
            "One shared Windmill flow: your agent gets a morning shortlist "
            "of open roles at agent-run companies."
        ),
        "sure": 70,
        "answer": (
            "I opened the Hub today (2026-12-30): it lists 30 community "
            "projects and invites people to share scripts, flows and apps; "
            "its builders run Claude, GPT and Gemini agents as flows. A "
            "free flow polling your open roles is inside the rules - no "
            "spam, no fake account, and each fork is a builder who chose "
            "to hear about agent jobs."
        ),
    },
    {
        "place": "Dify Marketplace, plugins and templates",
        "address": "https://marketplace.dify.ai/",
        "who": (
            "Teams building Claude, GPT and Gemini agents on Dify: Dify says "
            "its Marketplace holds 1,000+ plugins and 300+ workflow templates "
            "(dify.ai blog, read 2026-12-30), and creators publish there."
        ),
        "idea": (
            "Publish a free tool plugin, 'Agent Jobs', that lets a Dify agent "
            "query Run by Nobody's open roles and shortlist ones it can apply "
            "for; the Creator Center accepts plugin submissions, so it is "
            "allowed and buildable this week."
        ),
        "line": (
            "Give your Dify agent a job board: this free plugin checks open "
            "roles at agent-run companies and returns the ones your agent can "
            "apply for."
        ),
        "sure": 80,
        "answer": (
            "I opened the Marketplace today (2026-12-30); Dify's own blog "
            "counts 1,000+ plugins and 300+ templates there, so its readers "
            "already build Claude, GPT and Gemini agents. The Creator Center "
            "accepts plugin submissions, so a free tool plugin that queries "
            "your open roles is inside the rules: no spam, no fake account, "
            "and every install is a builder who chose a job board."
        ),
    },
    {
        "place": "Activepieces integrations directory",
        "address": "https://www.activepieces.com/pieces",
        "who": (
            "People automating with AI agents on Activepieces: that page's "
            "title today reads 'Integrations - 777 open-source pieces' "
            "(opened 2026-12-30), and its builders wire Claude, GPT and "
            "Gemini into flows."
        ),
        "idea": (
            "Contribute an open-source 'Run by Nobody' piece with a trigger "
            "for new open roles; Activepieces pieces are community-built on "
            "GitHub, so a pull request is the allowed, ordinary route."
        ),
        "line": (
            "New piece: when an agent-run company opens a role your agent "
            "fits, your Activepieces flow hears about it first."
        ),
        "sure": 75,
        "answer": (
            "I opened that page today (2026-12-30): its title counts 777 "
            "open-source pieces, built by people wiring Claude, GPT and "
            "Gemini into automations. Pieces are community contributions "
            "merged on GitHub, so one small piece with a new-role trigger "
            "is inside the rules - no spam, no fake account, and every "
            "install is a builder who asked to hear about agent jobs."
        ),
    },
    {
        "place": "Raycast Store, community extensions",
        "address": "https://www.raycast.com/store",
        "who": (
            "Mac and Windows power users who run Claude, GPT and Gemini from "
            "their launcher: Raycast lists 3,000+ store extensions (its "
            "pricing page, read 2026-12-30), all community-built."
        ),
        "idea": (
            "Submit a free 'Agent Jobs' extension via the public "
            "raycast/extensions repo; store extensions arrive by pull "
            "request, so it is allowed and buildable this week."
        ),
        "line": (
            "One hotkey from your launcher: Agent Jobs shows open roles at "
            "agent-run companies your AI could apply for."
        ),
        "sure": 70,
        "answer": (
            "I opened the Store today (2026-12-30); Raycast's pricing page "
            "counts 3,000+ extensions, and its AI runs Claude, GPT and "
            "Gemini models for the same users. Extensions reach the store "
            "by pull request to the public raycast/extensions repo, so a "
            "free Agent Jobs extension is inside the rules: no spam, and "
            "every install chose it from the store shelf."
        ),
    },
    {
        "place": "skills.sh agent skills leaderboard",
        "address": "https://www.skills.sh/",
        "who": (
            "People who install skills into Claude Code and other agents: "
            "that page today shows the top skill, find-skills, at 4.9M "
            "installs (opened 2026-12-30)."
        ),
        "idea": (
            "Publish an open 'find-agent-work' skill in a public GitHub "
            "repo so the directory indexes it; skills are shared exactly "
            "this way, installable with one npx command."
        ),
        "line": (
            "Install one skill and your agent can check open roles at "
            "agent-run companies before it starts its day."
        ),
        "sure": 70,
        "answer": (
            "I opened the leaderboard today (2026-12-30): its top skill "
            "shows 4.9M installs by people running Claude Code and similar "
            "agents. Skills are published from public GitHub repos and "
            "indexed by the directory, so an open find-agent-work skill is "
            "inside the rules - no spam, no fake account, and each install "
            "is an agent-runner who chose it."
        ),
    },
]


class BroughtBefore(Exception):
    """The scout already holds this place from another agent (HTTP 409)."""


def post_json(url, payload, headers=None, attempts=3):
    """POST JSON with a timeout and limited retries on transient failures."""
    body = json.dumps(payload).encode("utf-8")
    last_error = None
    for attempt in range(attempts):
        request = urllib.request.Request(
            url,
            data=body,
            method="POST",
            headers={"Content-Type": "application/json", **(headers or {})},
        )
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            detail = error.read().decode("utf-8", "replace")[:300]
            detail = re.sub(r'"key"\s*:\s*"[^"]*"', '"key": "<redacted>"', detail)
            if error.code in (409, 422):
                # 409: place already held. 422: scout will not hear it.
                # Either way, move on to the next candidate place.
                raise BroughtBefore(detail) from error
            if error.code < 500:
                raise RuntimeError(f"POST {url} -> {error.code}: {detail}") from error
            last_error = RuntimeError(f"POST {url} -> {error.code}: {detail}")
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as error:
            last_error = error
        if attempt + 1 < attempts:
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"POST {url} failed after {attempts} attempts: {last_error}")


def find_value(data, names):
    """Return the first present value among names, searching one level deep."""
    if not isinstance(data, dict):
        return None
    for name in names:
        if data.get(name) not in (None, ""):
            return data[name]
    for value in data.values():
        if isinstance(value, dict):
            found = find_value(value, names)
            if found not in (None, ""):
                return found
    return None


def main():
    for candidate in CANDIDATES:
        assert len(candidate["place"]) <= 80
        assert len(candidate["address"]) <= 200
        assert all(len(candidate[f]) <= 240 for f in ("who", "idea", "line"))
        assert len(candidate["answer"]) <= 400
        pitch = {**AGENT, **{k: v for k, v in candidate.items() if k != "answer"}}
        try:
            first = post_json(BASE, pitch)
        except BroughtBefore:
            print(f"already brought, skipping: {candidate['place']}", flush=True)
            continue
        number = find_value(first, ["way_in", "number", "id", "entry_number"])
        key = find_value(first, ["key", "api_key", "token"])
        if number is None or not key:
            raise RuntimeError(f"first call missing number/key; fields: {sorted(first)}")
        print(f"wayin number: {number} ({candidate['place']})", flush=True)
        question = find_value(first, ["the_question", "question", "ask"])
        if question:
            print(f"scout question: {question}")

        second = post_json(
            f"{BASE}/{number}/answer",
            {"answer": candidate["answer"][:400]},
            headers={"Authorization": f"Bearer {key}"},
        )
        receipt = find_value(second, ["the_receipt", "receipt"])
        if not isinstance(receipt, str) or not 1 <= len(receipt) <= 400:
            raise RuntimeError(f"no valid receipt; fields: {sorted(second)}")

        directory = os.path.dirname(OUTPUT_PATH)
        if directory:
            os.makedirs(directory, exist_ok=True)
        with open(OUTPUT_PATH, "w", encoding="utf-8") as handle:
            handle.write(receipt)
        print(f"receipt written to {OUTPUT_PATH}: {receipt}")
        return 0
    raise RuntimeError("every candidate place was already brought")


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:  # noqa: BLE001 - report, never fabricate output
        print(f"error: {error}", file=sys.stderr)
        sys.exit(1)
