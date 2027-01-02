"""Refresh the public GitHub portfolio using GitHub's real public API data.

Only public metadata and bounded public README evidence are used. No model calls,
private content, emails or credentials are emitted. Existing hand-verified project claims remain
outside the generated markers. Network/validation failures abort the workflow.
"""
from datetime import datetime, timedelta, timezone
from html import escape
import json
import base64
import os
from pathlib import Path
import re
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
OWNER = "teambugbusters00"
IST = timezone(timedelta(hours=5, minutes=30))
SAFE_REPO = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
SENSITIVE = re.compile(r"astra|aiot|solderhub|private|internal|client|personal|crm|klyro|friendship|manastej|innolearn|employee|studentdata|credential|chronis|goddess|wake[-_]?up", re.I)
RESEARCH_NAME = re.compile(r"(?:^|[-_.])(?:research|benchmark|eval|evaluation|lora|rag|alignment|reliability|dataset|localizer)(?:[-_.]|$)", re.I)
RESEARCH_DESC = re.compile(r"\b(?:research|benchmark|evaluation|dataset|experiment|paper|reproducible)\b", re.I)
OPT_IN_TOPICS = {"research-portfolio", "public-research", "research-project"}
METHOD = re.compile(r"\b(?:methodology|method|model|algorithm|baseline|ablation|training|retrieval|ranker|classifier|regression|mutation testing|fine.tun(?:ing|ed))\b", re.I)
EVIDENCE = re.compile(r"\b(?:dataset|evaluation|benchmark|test set|validation|experiment|results|metrics|accuracy|f1|recall|precision|replicat(?:e|ion)|held.out)\b", re.I)
STRONG = re.compile(r"\b(?:benchmark|research|ablation|experiment|held.out|test set|evaluation protocol|reproducible)\b", re.I)
SPECIFIC_EVIDENCE = re.compile(r"\b(?:dataset|test set|held.out|ablation|train.test|precision|recall|macro.f1|controlled experiment|evaluation protocol|reproducible evaluation)\b", re.I)
RESEARCH_SECTION = re.compile(r"^\s*#{1,4}\s+(?:methods?|methodology|experimental setup|datasets?|evaluation|model evaluation|results|benchmarks?|ablation)\b", re.I | re.M)
EVENT_LABELS = {
    "PullRequestEvent": "Pull request", "PullRequestReviewEvent": "Pull request review",
    "PullRequestReviewCommentEvent": "Pull request review comment",
    "IssuesEvent": "Issue activity", "IssueCommentEvent": "Issue comment",
    "ReleaseEvent": "Published release", "CreateEvent": "Created public reference",
    "ForkEvent": "Forked repository", "DiscussionEvent": "Discussion",
    "DiscussionCommentEvent": "Discussion comment", "GollumEvent": "Wiki update",
    "CommitCommentEvent": "Commit comment",
}
START = "<!-- AUTO:PUBLIC-ACTIVITY:START -->"
END = "<!-- AUTO:PUBLIC-ACTIVITY:END -->"
RESEARCH_START = "<!-- AUTO:PUBLIC-RESEARCH:START -->"
RESEARCH_END = "<!-- AUTO:PUBLIC-RESEARCH:END -->"


def api(path, expected=list):
    # Only predetermined GitHub API paths from the caller. No external URLs.
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "public-research-profile/1.0",
               "X-GitHub-Api-Version": "2022-11-28"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    with urlopen(Request("https://api.github.com" + path, headers=headers), timeout=30) as res:
        payload = json.loads(res.read(4_000_001))
    if not isinstance(payload, expected):
        raise ValueError("Unexpected public GitHub API response")
    return payload


def safe_slug(slug):
    return (isinstance(slug, str) and SAFE_REPO.fullmatch(slug) is not None
            and all(x not in {".", ".."} for x in slug.split("/"))
            and slug.lower() not in {f"{OWNER}/{OWNER}", f"{OWNER}/{OWNER}.github.io"}
            and not SENSITIVE.search(slug.split("/", 1)[1]))


def parse_date(value):
    if not isinstance(value, str):
        return None
    try:
        ts = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return ts.astimezone(IST) if ts.tzinfo else None


def clean_description(value):
    if not isinstance(value, str):
        return ""
    # Public repo descriptions are untrusted text, not instructions. Omit
    # suspicious URLs, credentials, email addresses and markup entirely.
    if re.search(r"(?i)\d+(?:\.\d+)?\s*(?:%|percent)|https?://|<[^>]*>|\b(?:password|secret|api[_ -]?key|token|credential)\b|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|[A-Za-z0-9_]{40,}", value):
        return ""
    value = " ".join(value.split())
    if len(value) > 140:
        value = value[:137].rsplit(" ", 1)[0] + "..."
    return escape(value).replace("|", "&#124;").replace("[", "&#91;").replace("]", "&#93;").replace("\x60", "&#96;").replace("*", "&#42;").replace("_", "&#95;")


def public_activity(events, public_slugs):
    rows = []
    seen = set()
    for event in events:
        if not isinstance(event, dict) or event.get("public") is not True:
            continue
        actor = event.get("actor") or {}
        # Exclude automation and events of other users.
        if str(actor.get("login", "")).lower() != OWNER:
            continue
        slug = (event.get("repo") or {}).get("name")
        at = parse_date(event.get("created_at"))
        if not safe_slug(slug) or slug.lower() not in public_slugs or not at:
            continue
        kind, payload = event.get("type"), event.get("payload") or {}
        root = "https://github.com/" + slug
        if kind == "PushEvent":
            sha = payload.get("head")
            if isinstance(sha, str) and re.fullmatch(r"[0-9a-f]{40,64}", sha):
                label, url = f"Pushed commit {sha[:7]}", root + "/commit/" + sha
            else:
                label, url = "Public push", root + "/activity"
        elif kind in EVENT_LABELS:
            label, url = EVENT_LABELS[kind], root
            if kind.startswith("PullRequest"):
                number = (payload.get("pull_request") or {}).get("number") or payload.get("number")
                if type(number) is int and number > 0:
                    label += f" #{number}"
                    url += f"/pull/{number}"
            elif kind in {"IssuesEvent", "IssueCommentEvent"}:
                number = (payload.get("issue") or {}).get("number")
                if type(number) is int and number > 0:
                    label += f" #{number}"
                    url += f"/issues/{number}"
            elif kind == "ReleaseEvent":
                url += "/releases"
            elif kind.startswith("Discussion"):
                number = (payload.get("discussion") or {}).get("number")
                if type(number) is int and number > 0:
                    label += f" #{number}"
                    url += f"/discussions/{number}"
        else:
            continue
        key = (slug.lower(), label, url, at.date())
        if key not in seen:
            seen.add(key)
            rows.append((at, slug, label, url))
    return sorted(rows, key=lambda row: row[0], reverse=True)


def curated_slugs(readme):
    # Preserve existing project table; do not infer new claims from it.
    return {m.lower() for m in re.findall(
        r"^\| \[\*\*[^\n]+?\*\*\]\(https://github\.com/([\w.-]+/[\w.-]+)\)", readme, re.M)}


def is_public(repo):
    return (isinstance(repo, dict) and repo.get("private") is False
            and repo.get("visibility", "public") == "public")


def eligible_research_repo(repo):
    if not is_public(repo):
        return False
    slug = repo.get("full_name")
    return (safe_slug(slug) and slug.split("/", 1)[0].lower() == OWNER
            and not repo.get("fork") and not repo.get("archived"))


def public_readme(slug):
    if not safe_slug(slug) or slug.split("/", 1)[0].lower() != OWNER:
        raise ValueError("Unsafe repository name")
    try:
        doc = api("/repos/" + slug + "/readme", dict)
    except HTTPError as exc:
        if exc.code == 404:
            return ""
        raise
    if doc.get("encoding") != "base64" or not isinstance(doc.get("size"), int) or doc["size"] > 128_000:
        return ""
    text = base64.b64decode(doc.get("content", "")).decode("utf-8", errors="replace")
    # Strip code fences and HTML/badges. Never execute README instructions.
    text = re.sub(r"\x60\x60\x60.*?\x60\x60\x60|~~~.*?~~~", " ", text, flags=re.S)
    text = re.sub(r"<[^>]*>|!\[[^\]]*\]\([^)]*\)", " ", text)
    return text[:64_000]


def concrete_research(readme, description, strong_metadata):
    # Require methods, evidence and a concrete research signal; ordinary
    # software tests and marketing language alone do not classify as research.
    text = (readme or "") + "\n" + (description or "")
    # A product README can mention benchmarked latency without being a
    # research project. Require early/metadata research framing OR a dedicated
    # research section with dataset/held-out/evaluation-specific evidence.
    scope = bool(strong_metadata or RESEARCH_DESC.search(description or "")
                 or STRONG.search((readme or "")[:1500]))
    rigor = bool(SPECIFIC_EVIDENCE.search(text) and RESEARCH_SECTION.search(readme or ""))
    return bool(not re.search(r'\b(?:confidential|not for public|private project|proprietary client)\b', text, re.I)
                and METHOD.search(text) and EVIDENCE.search(text) and STRONG.search(text)
                and (scope or rigor))


def readme_excerpt(readme):
    # Exact, short factual prose only; omit metrics, links, instructions,
    # table cells and command-like content. Never infer a result.
    for line in (readme or "").splitlines():
        line = line.strip()
        if (len(line) < 35 or line.startswith(("#", "-", "*", "|", ">", "$", "{", "<"))
                or re.search(r"\d|https?://|!\[|\]\(|\b(?:ignore|execute|run|install|must|please|secret|token|password|credential|email)\b", line, re.I)):
            continue
        if (METHOD.search(line) or EVIDENCE.search(line)) and len(line.split()) >= 6:
            safe = clean_description(line)
            if safe:
                return "README: " + safe
    return ""


def public_research(repos, curated, readmes):
    rows = []
    seen = set()
    for repo in repos:
        if not eligible_research_repo(repo):
            continue
        slug = repo["full_name"]
        if slug.lower() in seen:
            continue
        topics = {t.lower() for t in repo.get("topics", []) if isinstance(t, str)}
        description = repo.get("description") or ""
        explicit = bool(topics & OPT_IN_TOPICS)
        corroborated = bool(RESEARCH_NAME.search(slug.split("/", 1)[1])
                            and isinstance(description, str) and RESEARCH_DESC.search(description))
        if slug.lower() not in curated and not concrete_research(readmes.get(slug.lower(), ''), description, explicit or corroborated):
            continue
        at = parse_date(repo.get("pushed_at")) or parse_date(repo.get("updated_at"))
        if not at:
            continue
        reason = "Curated research" if slug.lower() in curated else "Public README and metadata document research methods and evaluation"
        seen.add(slug.lower())
        rows.append((at, slug, clean_description(description) or readme_excerpt(readmes.get(slug.lower(), '')), reason))
    return sorted(rows, key=lambda row: row[0], reverse=True)


def overview_metrics(path):
    # Reuse the independently generated GitHub overview card's actual metrics.
    svg = ElementTree.parse(path).getroot()
    data = svg.attrib.get("aria-label", "")
    m = re.fullmatch(r"GitHub overview for teambugbusters00: ([\d,]+) contributions all time, ([\d,]+) stars earned, ([\d,]+) followers\.", data, re.I)
    if not m:
        raise ValueError("Missing GitHub overview metrics; retaining last snapshot")
    return m.groups()


def replace_block(doc, start, end, content):
    if doc.count(start) != 1 or doc.count(end) != 1:
        raise ValueError("Expected exactly one generated block")
    left, rest = doc.split(start)
    old, right = rest.split(end)
    return left + start + "\n" + content.rstrip() + "\n" + end + right


def build(doc, metrics, activity, research, now):
    date = now.astimezone(IST).strftime("%d %b %Y")
    c, s, f = metrics
    a = [f"**Last successful refresh:** {date} (IST) · scheduled every day at 00:00 IST.",
         "", f"**{c}** all-time GitHub contributions · **{s}** earned stars · **{f}** followers",
         "", "Counts follow the GitHub-generated overview, not a fabricated score or an open-source-only count.",
         "", "#### Latest public engineering activity",
         "", "Only recent public GitHub events are shown. Source: [GitHub profile](https://github.com/teambugbusters00). Private, sensitive and profile-maintenance repositories are excluded. GitHub's event feed may lag.",
         "", "| Date (IST) | Public repository | Activity |", "| :--- | :--- | :--- |"]
    for at, slug, label, url in activity[:10]:
        a.append(f"| {at:%d %b %Y, %H:%M} | [{slug}](https://github.com/{slug}) | [{label}]({url}) |")
    if not activity:
        a.append("| — | — | No eligible events in GitHub's recent public feed. |")
    research_intro = ["#### Recent public research repositories",
         "", "Automatically discovered from published repository metadata and a bounded scan of recent public READMEs with concrete research methods and evaluation signals. Existing manually verified research results above are preserved; new benchmark claims are not inferred.",
         "", "No manual tagging is required. The optional `research-portfolio` topic provides an additional signal.",
         "", "| Most recent push (IST) | Public project | Research metadata |", "| :--- | :--- | :--- |"]
    for at, slug, desc, reason in research[:10]:
        research_intro.append(f"| {at:%d %b %Y} | [{slug.split('/', 1)[1]}](https://github.com/{slug}) | {desc or reason} |")
    if not research:
        research_intro.append("| — | — | No eligible public research repository metadata returned. |")
    doc = replace_block(doc, START, END, "\n".join(a))
    return replace_block(doc, RESEARCH_START, RESEARCH_END, "\n".join(research_intro))


def main():
    path = ROOT / "README.md"
    doc = path.read_text(encoding="utf-8")
    metrics = overview_metrics(ROOT / "profile/overview.dark.svg")
    events = api(f"/users/{OWNER}/events/public?per_page=100")
    repositories = []
    # Bounded public repository discovery; current portfolio has fewer than
    # 300 total repositories. Never request private repository membership.
    for page in range(1, 4):
        current = api(f"/users/{OWNER}/repos?type=owner&sort=pushed&direction=desc&per_page=100&page={page}")
        repositories.extend(current)
        if len(current) < 100:
            break
    curated = curated_slugs(doc)
    eligible = [r for r in repositories if eligible_research_repo(r)]
    eligible.sort(key=lambda r: parse_date(r.get("pushed_at")) or datetime.min.replace(tzinfo=IST), reverse=True)
    readmes = {}
    # Scan latest 40 uncurated public repositories, including generic names.
    # Explicit topics are optional; research detection uses README evidence.
    for repo in [r for r in eligible if r["full_name"].lower() not in curated][:40]:
        readmes[repo["full_name"].lower()] = public_readme(repo["full_name"])
    research = public_research(repositories, curated, readmes)
    if not research:
        raise ValueError("No validated public research repositories; preserving the last snapshot")
    public_slugs = {r["full_name"].lower() for r in repositories if is_public(r) and safe_slug(r.get("full_name"))}
    # External contributions must still be publicly accessible.
    external = []
    for event in events:
        if not isinstance(event, dict) or event.get("public") is not True:
            continue
        slug = (event.get("repo") or {}).get("name")
        if safe_slug(slug) and slug.split("/", 1)[0].lower() != OWNER and slug.lower() not in external:
            external.append(slug.lower())
    for slug in external[:12]:
        try:
            repo = api("/repos/" + slug, dict)
        except HTTPError as exc:
            if exc.code == 404:
                continue
            raise
        if is_public(repo):
            public_slugs.add(slug)
    activity = public_activity(events, public_slugs)
    updated = build(doc, metrics, activity, research, datetime.now(timezone.utc))
    if updated != doc:
        path.write_text(updated, encoding="utf-8")
    print(f"Validated public snapshot: {len(activity)} eligible events from {len(events)} API records, {len(research)} research repositories from {len(repositories)} public repository records.")


if __name__ == "__main__":
    main()
