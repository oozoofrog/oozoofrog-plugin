#!/usr/bin/env python3
"""Deterministic guardrails for developer SNS launches and community participation.

Enforces preflight account/cooldown/ratio gates, platform copy & AI-slop linting,
fact-binding checks, owner approval gating, and post-publish visibility/telemetry checks.
Uses Python standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

DEFAULT_PROFILE_PATH = Path("~/.config/dev-sns-launch/profile.json").expanduser()

URL_RE = re.compile(r"https?://\S+", re.IGNORECASE)
HASHTAG_RE = re.compile(r"(?<!\w)#[A-Za-z0-9_가-힣]+")
THREAD_PREFIX_RE = re.compile(r"^\s*\[(\d+)/(\d+)\]")
SEMVER_RE = re.compile(r"\bv?(\d+\.\d+\.\d+(?:-[A-Za-z0-9.]+)?)\b")
TOOLCHAIN_PREFIX_RE = re.compile(
    r"(?:iOS|iPadOS|macOS|watchOS|tvOS|visionOS|Xcode|Swift|Python|Node)\s+v?$",
    re.IGNORECASE,
)
PRICE_RE = re.compile(r"(?:\$\d+(?:\.\d{2})?|\d{1,3}(?:,\d{3})+원)")
EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001F5FF"
    "\U0001F600-\U0001F64F"
    "\U0001F680-\U0001F6FF"
    "\U0001F900-\U0001F9FF"
    "\U0001FA70-\U0001FAFF"
    "\u2600-\u26FF"
    "\u2700-\u27BF"
    "]+"
)

COMMUNITY_HELP_PLATFORMS = {"reddit", "stackoverflow", "swiftforums", "hn"}
PREFLIGHT_PLATFORMS = (
    "x", "hn", "geeknews", "reddit", "stackoverflow", "swiftforums", "producthunt", "threads", "linkedin",
)
DRAFT_PLATFORMS = frozenset(PREFLIGHT_PLATFORMS) | {"reply"}
# These sites forbid text that an AI wrote. A missing or different authored_by fails closed.
HUMAN_TEXT_RULES = {
    "hn": (
        "Hacker News forbids generated and AI-edited text",
        "https://news.ycombinator.com/newsguidelines.html",
    ),
    "geeknews": (
        "GeekNews forbids posts and comments that an AI agent writes or submits automatically",
        "https://news.hada.io/guidelines#ai-agent-policy",
    ),
}
HUMAN_TEXT_SITE_RES = {
    "hn": re.compile(r"\b(?:hn|hacker\s*-?news|ycombinator)\b"),
    "geeknews": re.compile(r"\b(?:gn|geek\s*-?news|hada\.io)\b|긱\s*뉴스"),
}
ACTIVITY_KINDS = ("promo", "help", "comment", "post")
LEDGER_STATUSES = ("visible", "removed", "dead", "pending")
# Character limits for plain-text posts (Threads 500, LinkedIn feed post 3000).
PLAIN_POST_LIMITS = {"threads": 500, "linkedin": 3000}
HELP_PACING_MINUTES = 10
X_INLINE_BACKTICK_RE = re.compile(r"`[^`\n]+`")
X_HEX_COLOR_RE = re.compile(r"(?<!\w)#(?:[0-9A-Fa-f]{6}|[0-9A-Fa-f]{3})\b")

VOTE_SOLICITATION_PATTERNS = (
    r"\bupvote\b",
    r"\blike and subscribe\b",
    r"\bplease star\b",
    r"\bfollow me\b",
    r"\bkarma\b",
    r"\bhelp me reach\b",
    r"추천\s*부탁",
    r"업보트",
    r"좋아요와\s*구독",
)

SELF_PROMO_HARD_PATTERNS = (
    r"\bdm me\b",
    r"\blink in bio\b",
    r"(?:[?&](?:ref|aff|tag|utm_[a-z_]+)=)",
    r"apps\.apple\.com/",
    r"testflight\.apple\.com/",
)

SELF_PROMO_WARN_PATTERNS = (
    r"\bcheck out\b",
    r"\bi built\b",
    r"\bmy app\b",
)

EN_SLOP_ERROR_PATTERNS = (
    r"\bgreat question\b",
    r"\bhope this helps\b",
    r"\bi['’]d be happy to\b",
    r"\bcertainly!",
    r"\bas an ai\b",
    r"\bin conclusion\b",
    r"\bdelve\b",
    r"\bseamless(?:ly)?\b",
    r"\bit['’]s worth noting\b",
    r"\bfeel free to\b",
)

EN_SLOP_WARN_PATTERNS = (
    r"\bleverage\b",
    r"\brobust\b",
)

KO_SLOP_PATTERNS = (
    r"발목을\s*잡았",
    r"게임\s*체인저",
    r"혁신적인\s*솔루션",
    r"압도적인\s*성능",
    r"단순한\s+[^.\n]{1,30}가\s*아닙니다",
    r"결론적으로\s+말씀드리면",
)

HN_HYPE_PATTERNS = (
    r"!",
    r"\brevolutionary\b",
    r"\bgame[- ]changer\b",
    r"\bnext[- ]gen\b",
    r"\b10x\b",
)

HN_FORBIDDEN_MD_PATTERNS = (
    (r"\*\*[^*\n]+\*\*", "HN comments do not render **bold** Markdown"),
    (r"\[[^\]]+\]\(https?://[^)]+\)", "HN comments do not render [text](url) Markdown; use plain URLs"),
    (r"`[^`\n]+`", "HN comments do not render backticks; indent code with 2 spaces"),
    (r"(?m)^#{1,6}\s+", "HN comments do not render # headings"),
)

REDDIT_DISCLOSURE_PATTERNS = (
    r"\bi built\b",
    r"\bi made\b",
    r"\bi['’]m the (?:author|developer|creator|maintainer)\b",
    r"\bmy open[- ]source\b",
    r"\bself[- ]promo\b",
    r"직접\s*만든",
    r"개발자입니다",
)

CHALLENGE_MARKERS = (
    "prove your humanity",
    "verify you are human",
    "cf-turnstile",
    "g-recaptcha",
    "recaptcha/api2/bframe",
    "hcaptcha",
    "blocked by network security",
)

DAY_NAMES = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")

# Official twitter-text v3 weight-1 code point ranges; all other code points count as weight 2.
X_WEIGHT_1_RANGES = (
    (0x0000, 0x10FF),
    (0x2000, 0x200D),
    (0x2010, 0x201F),
    (0x2032, 0x2037),
)


def parse_iso(value: str) -> datetime:
    raw = value.strip()
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    dt = datetime.fromisoformat(raw)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _is_x_weight_1(cp: int) -> bool:
    return any(lo <= cp <= hi for lo, hi in X_WEIGHT_1_RANGES)


def _segment_weight(segment: str) -> int:
    """Compute X weighted length for non-URL text, collapsing ZWJ emoji clusters to weight 2."""
    total = 0
    i = 0
    n = len(segment)
    while i < n:
        ch = segment[i]
        cp = ord(ch)
        # Skip variation selectors / skin-tone modifiers attached to a preceding character
        if cp in {0xFE0E, 0xFE0F} or 0x1F3FB <= cp <= 0x1F3FF:
            i += 1
            continue
        # If this code point starts a ZWJ sequence, consume the joined cluster as one emoji (weight 2)
        if i + 2 < n and ord(segment[i + 1]) == 0x200D:
            total += 2
            i += 1
            while i < n and ord(segment[i]) == 0x200D:
                i += 2  # skip ZWJ + joined code point
                while i < n and (ord(segment[i]) in {0xFE0E, 0xFE0F} or 0x1F3FB <= ord(segment[i]) <= 0x1F3FF):
                    i += 1
            continue
        total += 1 if _is_x_weight_1(cp) else 2
        i += 1
    return total


def x_weighted_length(text: str) -> int:
    """Compute X weighted character length (URLs=23, twitter-text v3 code point weights)."""
    length = 0
    pos = 0
    for match in URL_RE.finditer(text):
        segment = text[pos : match.start()]
        length += _segment_weight(segment) + 23
        pos = match.end()
    length += _segment_weight(text[pos:])
    return length


def normalize_version(value: str) -> str:
    return value.strip().lstrip("vV")


def normalize_price(value: str) -> str:
    return re.sub(r"[\s$,원]", "", value.strip())


class GuardInputError(Exception):
    """An input file could not be read or parsed; callers must fail closed."""


def load_json(path: Path) -> dict[str, Any]:
    # Open directly instead of Path.exists(): exists() hides PermissionError on some Pythons.
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise GuardInputError(f"File not found: {path}") from exc
    except OSError as exc:
        raise GuardInputError(f"Cannot read {path}: {exc.__class__.__name__}: {exc}") from exc
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise GuardInputError(f"Invalid JSON in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise GuardInputError(f"Expected a JSON object in {path}")
    return data


def load_profile(path: Path | None) -> dict[str, Any]:
    """Load --profile; only an absent default profile may fall back to {}."""
    if path is not None:
        return load_json(path)
    try:
        return load_json(DEFAULT_PROFILE_PATH)
    except GuardInputError as exc:
        if isinstance(exc.__cause__, FileNotFoundError):
            return {}
        raise


def load_ledger(path: Path | None, *, missing_ok: bool = True) -> list[dict[str, Any]]:
    if path is None:
        return []
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        if missing_ok:
            return []
        raise GuardInputError(f"Ledger not found: {path}") from exc
    except OSError as exc:
        raise GuardInputError(f"Cannot read ledger {path}: {exc.__class__.__name__}: {exc}") from exc
    except UnicodeDecodeError as exc:
        raise GuardInputError(f"Ledger {path} is not UTF-8: {exc}") from exc
    entries: list[dict[str, Any]] = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue
        try:
            entries.append(json.loads(stripped))
        except json.JSONDecodeError as exc:
            raise GuardInputError(f"Invalid JSONL at {path}:{lineno}: {exc}") from exc
    return entries


def record_entry(
    ledger_path: Path,
    *,
    platform: str,
    kind: str,
    status: str,
    date: str | None = None,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Validate and append one ledger line under an exclusive flock on <ledger>.lock."""
    errors: list[str] = []
    if platform not in PREFLIGHT_PLATFORMS:
        errors.append(f"record: unknown platform {platform!r}")
    if kind not in ACTIVITY_KINDS:
        errors.append(f"record: unknown kind {kind!r}")
    if status not in LEDGER_STATUSES:
        errors.append(f"record: unknown status {status!r}")
    if date is None:
        date = datetime.now(timezone.utc).isoformat(timespec="seconds")
    try:
        parse_iso(date)
    except ValueError:
        errors.append(f"record: date is not ISO-8601: {date!r}")
    if errors:
        return {"ok": False, "errors": errors, "warnings": []}

    try:
        import fcntl
    except ImportError:
        return {"ok": False, "errors": ["record: fcntl.flock is unavailable on this platform"], "warnings": []}

    entry: dict[str, Any] = {"date": date, "platform": platform, "kind": kind, "status": status}
    entry.update({k: v for k, v in (extra or {}).items() if v is not None})
    line = json.dumps(entry, ensure_ascii=False, separators=(",", ":")) + "\n"
    lock_path = ledger_path.with_name(ledger_path.name + ".lock")
    try:
        ledger_path.parent.mkdir(parents=True, exist_ok=True)
        with open(lock_path, "a", encoding="utf-8") as lock_file:
            fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
            try:
                with open(ledger_path, "a", encoding="utf-8") as ledger_file:
                    ledger_file.write(line)
                    ledger_file.flush()
                    os.fsync(ledger_file.fileno())
            finally:
                fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)
    except OSError as exc:
        return {
            "ok": False,
            "errors": [f"record: cannot write ledger {ledger_path}: {exc.__class__.__name__}: {exc}"],
            "warnings": [],
        }
    return {"ok": True, "recorded": entry, "errors": [], "warnings": []}


def check_preflight(
    *,
    platform: str,
    kind: str,
    community: str | None,
    profile: dict[str, Any],
    ledger: list[dict[str, Any]],
    now: datetime,
    signed_in_handle: str | None = None,
    is_open_source: bool | None = None,
    language: str | None = None,
    general_news_bypass: bool = False,
    delete_and_resubmit: bool = False,
    hn_karma: int | None = None,
) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    metrics: dict[str, Any] = {"platform": platform, "kind": kind, "community": community}

    accounts = profile.get("accounts", {})
    expected_handle = accounts.get(platform, {}).get("handle")
    if signed_in_handle is not None and expected_handle:
        if signed_in_handle.lstrip("@").lower() != str(expected_handle).lstrip("@").lower():
            errors.append(
                f"Account mismatch on {platform}: signed_in={signed_in_handle!r}, expected={expected_handle!r}"
            )

    if delete_and_resubmit:
        errors.append("Delete-and-resubmit is forbidden; request moderator vouch or wait out cooldown instead")

    visible = [e for e in ledger if e.get("status", "visible") == "visible"]

    # Server-side cooldowns count ALL submissions (including removed/deleted), not just visible ones.
    if platform == "geeknews" and kind == "promo":
        if general_news_bypass:
            errors.append("GeekNews general-news bypass for Show GN cooldown is forbidden")
        cooldown_days = int(profile.get("cooldowns", {}).get("geeknews_show_gn_days", 7))
        gn_posts = [
            parse_iso(e["date"])
            for e in ledger
            if e.get("platform") == "geeknews" and e.get("kind") == "promo" and e.get("date")
        ]
        if gn_posts:
            latest = max(gn_posts)
            elapsed = (now - latest).total_seconds() / 86400.0
            metrics["geeknews_days_since_last"] = round(elapsed, 2)
            if elapsed < cooldown_days:
                errors.append(
                    f"GeekNews Show GN cooldown active: {elapsed:.1f}d elapsed < {cooldown_days}d minimum (server code=216 risk)"
                )

    if platform == "x":
        spacing_hours = float(profile.get("cooldowns", {}).get("x_spacing_hours", 4))
        x_posts = [
            parse_iso(e["date"])
            for e in ledger
            if e.get("platform") == "x" and e.get("kind") in {"promo", "post"} and e.get("date")
        ]
        if x_posts:
            latest = max(x_posts)
            elapsed_h = (now - latest).total_seconds() / 3600.0
            metrics["x_hours_since_last"] = round(elapsed_h, 2)
            if elapsed_h < spacing_hours:
                errors.append(
                    f"X spacing gate: {elapsed_h:.2f}h since last post < {spacing_hours:.1f}h minimum"
                )
        other_x = [
            parse_iso(e["date"])
            for e in ledger
            if e.get("platform") == "x" and e.get("kind") not in {"promo", "post"} and e.get("date")
        ]
        if other_x and (now - max(other_x)).total_seconds() / 3600.0 < spacing_hours:
            warnings.append(f"Other X activity (comment/help) within the last {spacing_hours:.1f}h")

    if kind == "help":
        # Circuit-breaker: a [removed] entry stops autonomous help posting until marked resolved.
        community_key = community.lower() if community else None
        removed = [
            e
            for e in ledger
            if e.get("platform") == platform
            and e.get("status") == "removed"
            and e.get("resolved") is not True
            and (community_key is None or (e.get("community") or "").lower() == community_key)
        ]
        if removed:
            where = community or platform
            errors.append(
                f"[removed] circuit-breaker: {len(removed)} removed entr{'y' if len(removed) == 1 else 'ies'} in {where}; "
                "autonomous help posting is blocked until resolved (set \"resolved\": true after review)"
            )
        recent = [
            (now - parse_iso(e["date"])).total_seconds() / 60.0
            for e in ledger
            if e.get("platform") == platform and e.get("date")
        ]
        recent = [m for m in recent if m < HELP_PACING_MINUTES]
        if recent:
            metrics["minutes_since_last_activity"] = round(max(min(recent), 0.0), 2)
            errors.append(
                f"Rapid-fire pacing gate: <{HELP_PACING_MINUTES}m since last activity on {platform}"
            )

    if platform == "hn" and kind == "promo":
        min_karma = int(profile.get("thresholds", {}).get("hn_min_karma", 10))
        effective_karma = hn_karma if hn_karma is not None else accounts.get("hn", {}).get("karma")
        if effective_karma is not None and int(effective_karma) < min_karma:
            errors.append(
                f"HN low-karma gate: karma={effective_karma} < {min_karma} (high auto-[dead] risk for Show HN)"
            )
        recent_hn = sorted(
            [e for e in ledger if e.get("platform") == "hn" and e.get("date")],
            key=lambda e: parse_iso(e["date"]),
            reverse=True,
        )[:3]
        if recent_hn and all(e.get("kind") == "promo" for e in recent_hn):
            warnings.append(
                "Recent HN history is Show HN-only with no regular comments; build normal comment participation first"
            )

    if platform == "reddit" and kind == "promo":
        window_start = now - timedelta(days=30)
        recent_reddit = [
            e
            for e in visible
            if e.get("platform") == "reddit"
            and e.get("date")
            and parse_iso(e["date"]) >= window_start
        ]
        help_count = sum(1 for e in recent_reddit if e.get("kind") == "help")
        promo_count = sum(1 for e in recent_reddit if e.get("kind") == "promo")
        required_help = (promo_count + 1) * 9
        metrics["reddit_30d_visible_help"] = help_count
        metrics["reddit_30d_visible_promo"] = promo_count
        if help_count < required_help:
            errors.append(
                f"Reddit 9:1 ratio gate failed: {help_count} visible help vs {promo_count} visible promo in 30d (need >= {required_help} help before next promo)"
            )

        if not community:
            errors.append("Reddit promo preflight requires --community (e.g., r/iOSProgramming)")
        else:
            sub_key = community.lower()
            sub_rules_map = {k.lower(): v for k, v in profile.get("subreddits", {}).items()}
            sub_rule = sub_rules_map.get(sub_key)
            if not sub_rule:
                errors.append(f"Missing subreddit rule snapshot for {community} in local profile")
            else:
                fetched_at = sub_rule.get("fetched_at")
                if not fetched_at:
                    errors.append(f"Subreddit rule snapshot for {community} is missing fetched_at")
                else:
                    age_days = (now - parse_iso(fetched_at)).total_seconds() / 86400.0
                    metrics["sub_rule_age_days"] = round(age_days, 1)
                    if age_days > 30:
                        errors.append(
                            f"Subreddit rule snapshot for {community} is stale ({age_days:.1f}d > 30d); refresh before promo"
                        )

                allowed_days = [d.lower()[:3] for d in sub_rule.get("promo_days", [])]
                if allowed_days:
                    tz_name = sub_rule.get("timezone") or profile.get("timezone") or "UTC"
                    local_now = now.astimezone(ZoneInfo(tz_name))
                    today_name = DAY_NAMES[local_now.weekday()]
                    metrics["promo_day_timezone"] = tz_name
                    metrics["promo_day_local"] = today_name
                    if today_name not in allowed_days:
                        errors.append(
                            f"{community} promo allowed only on {allowed_days}, not {today_name} ({tz_name})"
                        )

                if sub_rule.get("open_source_only") and is_open_source is False:
                    errors.append(f"{community} allows open-source app promotion only")

                req_lang = sub_rule.get("language")
                if req_lang and language and language.lower() != req_lang.lower():
                    errors.append(f"{community} requires language={req_lang}, got {language}")

                max_per_year = sub_rule.get("max_promo_per_year")
                if max_per_year is not None:
                    year_start = now - timedelta(days=365)
                    sub_promos = [
                        e
                        for e in ledger
                        if e.get("platform") == "reddit"
                        and (e.get("community") or "").lower() == sub_key
                        and e.get("kind") == "promo"
                        and e.get("date")
                        and parse_iso(e["date"]) >= year_start
                    ]
                    if len(sub_promos) >= int(max_per_year):
                        errors.append(
                            f"{community} annual promo limit reached ({len(sub_promos)}/{max_per_year} in last 365d)"
                        )

                min_help = int(sub_rule.get("min_help_comments", 10))
                min_span = int(sub_rule.get("min_span_days", 14))
                sub_helps = [
                    parse_iso(e["date"])
                    for e in visible
                    if e.get("platform") == "reddit"
                    and (e.get("community") or "").lower() == sub_key
                    and e.get("kind") == "help"
                    and e.get("date")
                ]
                metrics["sub_visible_help_count"] = len(sub_helps)
                if len(sub_helps) < min_help:
                    errors.append(
                        f"{community} warmup gate: {len(sub_helps)} visible help comments < {min_help} required"
                    )
                elif len(sub_helps) >= 2:
                    span_days = (max(sub_helps) - min(sub_helps)).total_seconds() / 86400.0
                    metrics["sub_help_span_days"] = round(span_days, 1)
                    if span_days < min_span:
                        errors.append(
                            f"{community} warmup span gate: {span_days:.1f}d < {min_span}d required"
                        )

    return {"ok": len(errors) == 0, "errors": errors, "warnings": warnings, "metrics": metrics}


def _extract_product_versions(text: str, product_name: str | None) -> set[str]:
    if product_name:
        pat = re.compile(
            re.escape(product_name) + r"\s+v?(\d+\.\d+\.\d+(?:-[A-Za-z0-9.]+)?)\b",
            re.IGNORECASE,
        )
        return {normalize_version(m.group(1)) for m in pat.finditer(text)}

    versions: set[str] = set()
    for match in SEMVER_RE.finditer(text):
        prefix = text[max(0, match.start() - 24) : match.start()]
        if TOOLCHAIN_PREFIX_RE.search(prefix):
            continue
        versions.add(normalize_version(match.group(1)))
    return versions


def check_draft(
    draft: dict[str, Any],
    profile: dict[str, Any],
    *,
    require_approval: bool = False,
) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []

    platform = str(draft.get("platform", "")).lower()
    kind = str(draft.get("kind", "promo")).lower()
    language = str(draft.get("language", "en")).lower()
    title = str(draft.get("title", "") or "")
    body = str(draft.get("body", "") or "")
    posts = draft.get("posts") if isinstance(draft.get("posts"), list) else None
    first_comment = str(draft.get("first_comment", "") or "")

    full_text = "\n".join(
        part
        for part in [title, body, first_comment, *([str(p) for p in posts] if posts else [])]
        if part
    )

    if platform not in DRAFT_PLATFORMS:
        errors.append(f"Unknown draft platform {platform!r}; expected one of {sorted(DRAFT_PLATFORMS)}")

    # 0. Sites that accept only text written by a person
    site = platform
    if platform == "reply":
        if not str(draft.get("site") or "").strip():
            errors.append("Reply gate: name the target site in 'site' (for example 'x', 'youtube', 'hn')")
        target = f"{draft.get('site') or ''} {draft.get('community') or ''}".lower()
        site = next((name for name, pattern in HUMAN_TEXT_SITE_RES.items() if pattern.search(target)), platform)
    if site in HUMAN_TEXT_RULES and draft.get("authored_by") != "human":
        rule, source = HUMAN_TEXT_RULES[site]
        errors.append(
            f"Human-text gate: {rule} ({source}). Give the owner facts and check results only; "
            "the owner writes and submits the text. Set authored_by='human' only for text the owner wrote"
        )

    # 1. Explicit owner approval gate
    if require_approval:
        approved = draft.get("owner_approved") is True
        approved_at = draft.get("approved_at")
        draft_id = draft.get("draft_id")
        approved_draft_id = draft.get("approved_draft_id")
        if not approved or not approved_at:
            errors.append("Approval gate: owner_approved=true and approved_at are required before publish")
        if not draft_id or approved_draft_id != draft_id:
            errors.append(
                "Approval gate: approved_draft_id must match draft_id (blanket approval is not accepted)"
            )

    # 2. Universal vote/engagement solicitation red-lines
    for pattern in VOTE_SOLICITATION_PATTERNS:
        if re.search(pattern, full_text, re.IGNORECASE):
            errors.append(f"Vote/engagement solicitation blocked: matched /{pattern}/")

    # 3. Community help-draft gates (Reddit, Stack Overflow, Swift Forums, HN)
    if platform in COMMUNITY_HELP_PLATFORMS and kind == "help":
        if draft.get("has_existing_good_answer") is True:
            errors.append("Duplicate check: thread already has an accepted or upvoted answer")
        q_age = draft.get("question_age_hours")
        if q_age is not None and float(q_age) > 48:
            errors.append(f"Stale question candidate: question_age_hours={q_age} > 48")
        for pattern in SELF_PROMO_HARD_PATTERNS:
            if re.search(pattern, full_text, re.IGNORECASE):
                errors.append(f"Self-promotion red-line in non-promo draft: matched /{pattern}/")
        for pattern in SELF_PROMO_WARN_PATTERNS:
            if re.search(pattern, full_text, re.IGNORECASE):
                warnings.append(f"Possible self-promo phrasing in help draft: matched /{pattern}/")
        for token in profile.get("own_assets", []):
            tok = str(token).strip()
            if tok and re.search(r"(?<!\w)" + re.escape(tok) + r"(?!\w)", full_text, re.IGNORECASE):
                errors.append(f"Non-promo draft mentions own asset from profile: {tok!r}")
        word_count = len(body.split())
        if word_count > 180:
            errors.append(f"Community help comment exceeds 180 words ({word_count})")
        fence_blocks = len(re.findall(r"```", body)) // 2
        if fence_blocks > 1:
            warnings.append(f"Community help comment has {fence_blocks} code blocks (prefer <= 1)")
        evidence = draft.get("evidence") or []
        if not isinstance(evidence, list) or len(evidence) == 0:
            errors.append(
                "Evidence gate: help draft requires at least one evidence entry (path:line, SDK+symbol, or repro); state is 'needs reproduction'"
            )

    # 4. Platform-specific checks
    if platform == "x":
        items = [str(p) for p in posts] if posts else ([body] if body else [])
        if not items:
            errors.append("X draft requires body or posts[]")
        for idx, item in enumerate(items, start=1):
            wlen = x_weighted_length(item)
            if wlen > 280:
                errors.append(f"X post {idx} exceeds 280 weighted chars ({wlen})")
            tags = HASHTAG_RE.findall(item)
            if len(tags) > 2:
                errors.append(f"X post {idx} has {len(tags)} hashtags (max 2)")
            if idx == 1 and URL_RE.search(item) and not draft.get("allow_link_in_post_1"):
                warnings.append("X post 1 contains a URL; move links to a reply to avoid bare-link reach penalty")
            if X_INLINE_BACKTICK_RE.search(item):
                warnings.append(f"X post {idx} uses inline `backticks`; X does not render code formatting")
            hex_colors = X_HEX_COLOR_RE.findall(item)
            if hex_colors:
                warnings.append(
                    f"X post {idx} contains hex color literal(s) {hex_colors}; X parses #RRGGBB as a broken hashtag"
                )
        if len(items) > 1:
            expected_total = len(items)
            numbered = [THREAD_PREFIX_RE.match(p) for p in items]
            if any(numbered):
                for idx, m in enumerate(numbered, start=1):
                    if not m or int(m.group(1)) != idx or int(m.group(2)) != expected_total:
                        errors.append(
                            f"X thread numbering continuity broken at post {idx} (expected [{idx}/{expected_total}])"
                        )

    elif platform == "hn":
        if kind == "promo":
            if not title.startswith("Show HN:"):
                errors.append("Show HN title must start with 'Show HN:'")
            if len(title) > 80:
                errors.append(f"Show HN title exceeds 80 chars ({len(title)})")
            if EMOJI_RE.search(title):
                errors.append("Show HN title must not contain emojis")
            for pattern in HN_HYPE_PATTERNS:
                if re.search(pattern, title, re.IGNORECASE):
                    errors.append(f"Show HN title hype/punctuation blocked: matched /{pattern}/")
        comment_text = first_comment or body
        for pattern, reason in HN_FORBIDDEN_MD_PATTERNS:
            if re.search(pattern, comment_text):
                errors.append(reason)

    elif platform == "geeknews":
        if kind == "promo":
            if len(body.strip()) < 120:
                errors.append(f"GeekNews Show GN body too short ({len(body.strip())} chars < 120)")
            sections = draft.get("sections", {})
            for req_key in ("what_was_built", "technical_tradeoffs", "honest_limits"):
                if not sections.get(req_key):
                    errors.append(f"GeekNews Show GN missing required section: {req_key}")

    elif platform == "reddit" and kind == "promo":
        if not any(re.search(p, full_text, re.IGNORECASE) for p in REDDIT_DISCLOSURE_PATTERNS):
            errors.append("Reddit promo post must plainly disclose that the author built the product")

    elif platform in PLAIN_POST_LIMITS:
        limit = PLAIN_POST_LIMITS[platform]
        items = [str(p) for p in posts] if posts else ([body] if body else [])
        if not items:
            errors.append(f"{platform} draft requires body or posts[]")
        for idx, item in enumerate(items, start=1):
            if len(item) > limit:
                errors.append(f"{platform} post {idx} exceeds {limit} chars ({len(item)})")

    elif platform == "reply":
        if EMOJI_RE.search(full_text):
            errors.append("Reply tone lint: emojis are disallowed in short conversational owner replies")
        if "「" in full_text or "」" in full_text:
            errors.append("Reply tone lint: decorative brackets (「」) are disallowed in replies")
        if URL_RE.search(full_text) and not draft.get("url_requested"):
            errors.append("Reply tone lint: unsolicited promo URL in short reply")

    # 5. AI-slop & filler lint
    if language.startswith("en"):
        for pattern in EN_SLOP_ERROR_PATTERNS:
            if re.search(pattern, full_text, re.IGNORECASE):
                errors.append(f"English AI-slop/filler detected: matched /{pattern}/")
        for pattern in EN_SLOP_WARN_PATTERNS:
            if re.search(pattern, full_text, re.IGNORECASE):
                warnings.append(f"Possible English buzzword: matched /{pattern}/")

    if language.startswith("ko"):
        for pattern in KO_SLOP_PATTERNS:
            if re.search(pattern, full_text):
                errors.append(f"Korean AI-slop/translated-ese detected: matched /{pattern}/")

    # Language-neutral structural tells across all draft languages
    if full_text.count("—") >= 3:
        warnings.append(f"High em-dash density ({full_text.count('—')} em-dashes); tighten prose")
    if re.search(r"(?m)^\s*[-*]\s*\*\*[^*\n]+:\*\*", full_text):
        warnings.append("Bolded mini-headers in bullets detected; use plain prose")
    if re.search(r"(?m)^\s*" + EMOJI_RE.pattern, full_text):
        errors.append("Emoji bullets detected")

    # 6. Fact-binding manifest check (required for promo drafts)
    facts = draft.get("facts")
    if kind == "promo":
        if not isinstance(facts, dict) or not facts.get("verified_at"):
            errors.append("Fact-binding gate: promo draft requires facts.verified_at from live repo/store check")
        else:
            expected_version = normalize_version(str(facts.get("version", "")))
            if expected_version:
                product_name = str(facts.get("product_name", "")).strip() or None
                mentioned_versions = _extract_product_versions(full_text, product_name)
                mismatched = sorted(v for v in mentioned_versions if v != expected_version)
                if mismatched:
                    errors.append(
                        f"Fact-binding version drift: draft mentions {mismatched}, verified version is {expected_version}"
                    )
            expected_price = normalize_price(str(facts.get("price", "")))
            if expected_price:
                mentioned_prices = {normalize_price(p) for p in PRICE_RE.findall(full_text)}
                mismatched_prices = sorted(p for p in mentioned_prices if p != expected_price)
                if mismatched_prices:
                    errors.append(
                        f"Fact-binding price drift: draft mentions {mismatched_prices}, verified price is {expected_price}"
                    )

    return {"ok": len(errors) == 0, "errors": errors, "warnings": warnings}


def check_postpublish(payload: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    actions: list[str] = []

    platform = str(payload.get("platform", "")).lower()
    if platform not in DRAFT_PLATFORMS:
        errors.append(f"Unknown postcheck platform {platform!r}; expected one of {sorted(DRAFT_PLATFORMS)}")
    html = str(payload.get("html_snippet", "") or "")
    html_bytes = payload.get("html_bytes")

    lower_html = html.lower()
    for marker in CHALLENGE_MARKERS:
        if marker in lower_html:
            errors.append(f"Challenge/CAPTCHA hard stop detected: matched {marker!r}; do not bypass")
    if platform == "reddit" and html_bytes is not None and int(html_bytes) < 10_000:
        errors.append(
            f"Reddit response suspiciously small ({html_bytes} bytes < 10000); likely challenge page — use logged-in browser HTML"
        )

    status = str(payload.get("visibility_status", "live")).lower()
    if status in {"dead", "removed", "deleted"}:
        errors.append(f"Post visibility is {status!r}; block 48h monitoring schedule")
        actions.append("Mark ledger entry status='" + status + "' and exclude from 9:1 ratio")
        if platform == "hn":
            actions.append("Do not delete and resubmit; send moderator vouch email if eligible")
        elif platform == "reddit":
            actions.append("Pause posting in this subreddit until CQS/warmup improves")

    telemetry = payload.get("telemetry_48h")
    if isinstance(telemetry, dict) and platform == "x":
        if telemetry.get("reply_count") == 0 and telemetry.get("spam_replies_expanded") is not True:
            errors.append(
                "X 48h telemetry rejected: reply_count=0 requires spam_replies_expanded=true ('Show probable spam')"
            )

    return {"ok": len(errors) == 0, "errors": errors, "warnings": warnings, "actions": actions}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Guardrail linter for developer SNS launches.")
    parser.add_argument(
        "--profile", type=Path, default=None, help=f"Path to local profile JSON (default {DEFAULT_PROFILE_PATH})"
    )
    parser.add_argument("--ledger", type=Path, default=None, help="Path to local JSONL campaign ledger")
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    sub = parser.add_subparsers(dest="command", required=True)

    p_pre = sub.add_parser("preflight", help="Check cooldowns, ratio, karma, and subreddit gates")
    p_pre.add_argument(
        "--platform",
        required=True,
        choices=PREFLIGHT_PLATFORMS,
    )
    p_pre.add_argument("--kind", default="promo", choices=("promo", "help", "comment"))
    p_pre.add_argument("--community", default=None)
    p_pre.add_argument("--signed-in-handle", default=None)
    p_pre.add_argument("--now", default=None, help="ISO-8601 timestamp override for deterministic tests")
    p_pre.add_argument("--open-source", choices=("true", "false"), default=None)
    p_pre.add_argument("--language", default=None)
    p_pre.add_argument("--general-news-bypass", action="store_true")
    p_pre.add_argument("--delete-and-resubmit", action="store_true")
    p_pre.add_argument("--hn-karma", type=int, default=None)

    p_chk = sub.add_parser("check", help="Lint a draft JSON file before owner approval or publish")
    p_chk.add_argument("draft", type=Path, help="Path to draft JSON file")
    p_chk.add_argument("--require-approval", action="store_true")

    p_post = sub.add_parser("postcheck", help="Validate post-publish visibility, CAPTCHA stop, and 48h telemetry")
    p_post.add_argument("payload", type=Path, help="Path to post-publish/telemetry JSON file")

    p_rec = sub.add_parser("record", help="Append one entry to the JSONL ledger under an exclusive flock")
    p_rec.add_argument("--platform", required=True, choices=PREFLIGHT_PLATFORMS)
    p_rec.add_argument("--kind", required=True, choices=ACTIVITY_KINDS)
    p_rec.add_argument("--status", required=True, choices=LEDGER_STATUSES)
    p_rec.add_argument("--date", default=None, help="ISO-8601 timestamp (default: now, UTC)")
    for optional in ("community", "url", "bot", "persona", "style", "type", "note"):
        p_rec.add_argument(f"--{optional}", default=None)

    args = parser.parse_args(argv)
    try:
        result = _run(args)
    except (GuardInputError, ValueError, KeyError, TypeError) as exc:
        # Any unreadable or malformed input fails closed with a JSON error, never a silent pass.
        result = {"ok": False, "errors": [f"{exc.__class__.__name__}: {exc}"], "warnings": []}
    _emit(args, result)
    return 0 if result["ok"] else 1


def _run(args: argparse.Namespace) -> dict[str, Any]:
    profile = load_profile(args.profile)
    ledger_path = args.ledger or (Path(profile["ledger_path"]).expanduser() if profile.get("ledger_path") else None)

    if args.command == "record":
        if ledger_path is None:
            return {"ok": False, "errors": ["record requires --ledger or profile ledger_path"], "warnings": []}
        extra = {k: getattr(args, k) for k in ("community", "url", "bot", "persona", "style", "type", "note")}
        return record_entry(
            ledger_path, platform=args.platform, kind=args.kind, status=args.status, date=args.date, extra=extra
        )

    if args.command == "preflight":
        try:
            now = parse_iso(args.now) if args.now else datetime.now(timezone.utc)
        except ValueError as exc:
            raise GuardInputError(f"--now is not ISO-8601: {args.now!r}") from exc
        # An explicit --ledger must exist; an uncreated profile ledger_path means no history yet.
        ledger = load_ledger(ledger_path, missing_ok=args.ledger is None)
        is_oss = None if args.open_source is None else (args.open_source == "true")
        result = check_preflight(
            platform=args.platform,
            kind=args.kind,
            community=args.community,
            profile=profile,
            ledger=ledger,
            now=now,
            signed_in_handle=args.signed_in_handle,
            is_open_source=is_oss,
            language=args.language,
            general_news_bypass=args.general_news_bypass,
            delete_and_resubmit=args.delete_and_resubmit,
            hn_karma=args.hn_karma,
        )
    elif args.command == "check":
        result = check_draft(load_json(args.draft), profile, require_approval=args.require_approval)
    else:
        result = check_postpublish(load_json(args.payload))
    return result


def _emit(args: argparse.Namespace, result: dict[str, Any]) -> None:
    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        status_label = "PASS" if result["ok"] else "BLOCKED"
        print(f"## sns_guard {args.command}: {status_label}")
        for err in result.get("errors", []):
            print(f"- ERROR: {err}")
        for warn in result.get("warnings", []):
            print(f"- WARN: {warn}")
        for act in result.get("actions", []):
            print(f"- ACTION: {act}")
        if "recorded" in result:
            print(f"- RECORDED: {json.dumps(result['recorded'], ensure_ascii=False)}")


if __name__ == "__main__":
    raise SystemExit(main())
