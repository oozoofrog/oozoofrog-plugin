"""Unit tests for dev-sns-launch sns_guard.py mechanical guardrails."""
from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import sns_guard  # noqa: E402

try:
    import fcntl  # noqa: F401

    HAS_FLOCK = True
except ImportError:  # Windows
    HAS_FLOCK = False


BASE_NOW = datetime(2026, 12, 12, 12, 0, 0, tzinfo=timezone.utc)  # Saturday UTC


def sample_profile() -> dict:
    return {
        "timezone": "Asia/Seoul",
        "accounts": {
            "x": {"handle": "@exampledev"},
            "hn": {"handle": "exampledev", "karma": 25},
            "reddit": {"handle": "u/exampledev"},
            "geeknews": {"handle": "exampledev"},
        },
        "cooldowns": {
            "geeknews_show_gn_days": 7,
            "x_spacing_hours": 4,
        },
        "thresholds": {
            "hn_min_karma": 10,
        },
        "own_assets": ["ExampleApp", "exampledev.dev", "Focus", "id123456789"],
        "subreddits": {
            "r/iOSProgramming": {
                "fetched_at": "2026-12-01T00:00:00Z",
                "promo_days": ["sat"],
                "timezone": "Asia/Seoul",
                "max_promo_per_year": 1,
                "min_help_comments": 10,
                "min_span_days": 14,
            },
            "r/SwiftUI": {
                "fetched_at": "2026-12-01T00:00:00Z",
                "open_source_only": True,
                "language": "en",
                "min_help_comments": 10,
                "min_span_days": 14,
            },
        },
    }


def ten_visible_help_entries(sub: str, now: datetime) -> list[dict]:
    return [
        {
            "date": (now - timedelta(days=20 - i * 2)).isoformat(),
            "platform": "reddit",
            "community": sub,
            "kind": "help",
            "status": "visible",
        }
        for i in range(10)
    ]


class PreflightTests(unittest.TestCase):
    def test_account_mismatch_blocks(self) -> None:
        res = sns_guard.check_preflight(
            platform="reddit",
            kind="help",
            community="r/SwiftUI",
            profile=sample_profile(),
            ledger=[],
            now=BASE_NOW,
            signed_in_handle="u/throwaway99",
        )
        self.assertFalse(res["ok"])
        self.assertTrue(any("Account mismatch" in e for e in res["errors"]))

    def test_geeknews_cooldown_counts_removed_submissions_and_blocks_bypass(self) -> None:
        ledger = [
            {
                "date": (BASE_NOW - timedelta(days=1)).isoformat(),
                "platform": "geeknews",
                "kind": "promo",
                "status": "removed",
            }
        ]
        res = sns_guard.check_preflight(
            platform="geeknews",
            kind="promo",
            community=None,
            profile=sample_profile(),
            ledger=ledger,
            now=BASE_NOW,
            general_news_bypass=True,
        )
        self.assertFalse(res["ok"])
        self.assertTrue(any("code=216" in e for e in res["errors"]))
        self.assertTrue(any("general-news bypass" in e for e in res["errors"]))

    def test_x_spacing_gate(self) -> None:
        ledger = [
            {"date": (BASE_NOW - timedelta(hours=2)).isoformat(), "platform": "x", "kind": "promo", "status": "removed"}
        ]
        res = sns_guard.check_preflight(
            platform="x", kind="promo", community=None, profile=sample_profile(), ledger=ledger, now=BASE_NOW
        )
        self.assertFalse(res["ok"])
        self.assertTrue(any("X spacing gate" in e for e in res["errors"]))

    def test_hn_low_karma_and_delete_resubmit_block(self) -> None:
        res = sns_guard.check_preflight(
            platform="hn",
            kind="promo",
            community=None,
            profile=sample_profile(),
            ledger=[],
            now=BASE_NOW,
            hn_karma=1,
            delete_and_resubmit=True,
        )
        self.assertFalse(res["ok"])
        self.assertTrue(any("HN low-karma gate" in e for e in res["errors"]))
        self.assertTrue(any("Delete-and-resubmit" in e for e in res["errors"]))

    def test_reddit_promo_requires_community_and_respects_timezone(self) -> None:
        # Missing community must fail even with 10 visible help comments
        res_no_sub = sns_guard.check_preflight(
            platform="reddit",
            kind="promo",
            community=None,
            profile=sample_profile(),
            ledger=ten_visible_help_entries("r/iOSProgramming", BASE_NOW),
            now=BASE_NOW,
        )
        self.assertFalse(res_no_sub["ok"])
        self.assertTrue(any("requires --community" in e for e in res_no_sub["errors"]))

        # Friday 23:30 UTC == Saturday 08:30 KST -> allowed in Asia/Seoul Saturday-only sub
        fri_utc_sat_kst = datetime(2026, 12, 11, 23, 30, 0, tzinfo=timezone.utc)
        res_kst = sns_guard.check_preflight(
            platform="reddit",
            kind="promo",
            community="r/iOSProgramming",
            profile=sample_profile(),
            ledger=ten_visible_help_entries("r/iOSProgramming", fri_utc_sat_kst),
            now=fri_utc_sat_kst,
            signed_in_handle="u/exampledev",
        )
        self.assertTrue(res_kst["ok"], res_kst)

    def test_reddit_9_to_1_excludes_removed_and_enforces_sub_rules(self) -> None:
        ledger = ten_visible_help_entries("r/iOSProgramming", BASE_NOW)
        ledger[0]["status"] = "removed"
        res = sns_guard.check_preflight(
            platform="reddit",
            kind="promo",
            community="r/iOSProgramming",
            profile=sample_profile(),
            ledger=ledger,
            now=BASE_NOW,
        )
        self.assertFalse(res["ok"])
        self.assertTrue(any("warmup gate" in e for e in res["errors"]))

        sunday = BASE_NOW + timedelta(days=1)
        res_sun = sns_guard.check_preflight(
            platform="reddit",
            kind="promo",
            community="r/iOSProgramming",
            profile=sample_profile(),
            ledger=ten_visible_help_entries("r/iOSProgramming", sunday),
            now=sunday,
        )
        self.assertFalse(res_sun["ok"])
        self.assertTrue(any("promo allowed only on ['sat']" in e for e in res_sun["errors"]))

    def test_reddit_stale_rules_and_oss_gate(self) -> None:
        prof = sample_profile()
        prof["subreddits"]["r/SwiftUI"]["fetched_at"] = "2026-10-01T00:00:00Z"
        res = sns_guard.check_preflight(
            platform="reddit",
            kind="promo",
            community="r/SwiftUI",
            profile=prof,
            ledger=ten_visible_help_entries("r/SwiftUI", BASE_NOW),
            now=BASE_NOW,
            is_open_source=False,
            language="ko",
        )
        self.assertFalse(res["ok"])
        self.assertTrue(any("stale" in e for e in res["errors"]))
        self.assertTrue(any("open-source" in e for e in res["errors"]))
        self.assertTrue(any("language=en" in e for e in res["errors"]))


class DraftLintTests(unittest.TestCase):
    def test_approval_gate_requires_matching_draft_id(self) -> None:
        draft = {
            "draft_id": "d-101",
            "platform": "x",
            "kind": "promo",
            "language": "ko",
            "body": "SwiftPM 0.2.0 릴리스에서 HTML 파싱 속도를 28% 줄였습니다.",
            "facts": {"version": "0.2.0", "verified_at": "2026-12-12T10:00:00Z"},
            "owner_approved": True,
            "approved_at": "2026-12-12T10:05:00Z",
            "approved_draft_id": "d-999",
        }
        res = sns_guard.check_draft(draft, sample_profile(), require_approval=True)
        self.assertFalse(res["ok"])
        self.assertTrue(any("approved_draft_id" in e for e in res["errors"]))

        draft["approved_draft_id"] = "d-101"
        res_ok = sns_guard.check_draft(draft, sample_profile(), require_approval=True)
        self.assertTrue(res_ok["ok"], res_ok)

    def test_x_weighted_length_arrows_zwj_and_thread_rules(self) -> None:
        self.assertEqual(20, sns_guard.x_weighted_length("→" * 10))
        # ZWJ family emoji cluster should count as 2, not 8
        self.assertEqual(2, sns_guard.x_weighted_length("👨‍👩‍👧‍👦"))

        draft = {
            "platform": "x",
            "kind": "promo",
            "language": "ko",
            "posts": [
                "[1/2] 링크 포함 첫 글 https://example.com #swift #ios #mac",
                "[3/2] " + ("가" * 145),
            ],
            "facts": {"verified_at": "2026-12-12T10:00:00Z"},
        }
        res = sns_guard.check_draft(draft, sample_profile())
        self.assertFalse(res["ok"])
        self.assertTrue(any("hashtags" in e for e in res["errors"]))
        self.assertTrue(any("numbering continuity" in e for e in res["errors"]))
        self.assertTrue(any("exceeds 280 weighted chars" in e for e in res["errors"]))
        self.assertTrue(any("move links to a reply" in w for w in res["warnings"]))

    def test_show_hn_title_and_formatdoc_rules(self) -> None:
        bad = {
            "platform": "hn",
            "kind": "promo",
            "language": "en",
            "title": "My Revolutionary 10x Parser!",
            "first_comment": "# Heading\nCheck **bold** and [docs](https://example.com) and `code`.",
            "facts": {"verified_at": "2026-12-12T10:00:00Z"},
        }
        res = sns_guard.check_draft(bad, sample_profile())
        self.assertFalse(res["ok"])
        self.assertTrue(any("Show HN:" in e for e in res["errors"]))
        self.assertTrue(any("**bold**" in e for e in res["errors"]))
        self.assertTrue(any("[text](url)" in e for e in res["errors"]))
        self.assertTrue(any("backticks" in e for e in res["errors"]))
        self.assertTrue(any("# headings" in e for e in res["errors"]))

        good = {
            "platform": "hn",
            "kind": "promo",
            "language": "en",
            "authored_by": "human",
            "title": "Show HN: Pure-Swift HTML readability parser with DOM tests",
            "first_comment": "Built this for offline reading on iOS. Plain URL: https://example.com\n\n*Trade-off*: slower than libxml2 on 5MB files.",
            "facts": {"verified_at": "2026-12-12T10:00:00Z"},
        }
        res_ok = sns_guard.check_draft(good, sample_profile())
        self.assertTrue(res_ok["ok"], res_ok)

    def test_human_text_gate_on_hn_and_geeknews(self) -> None:
        drafts = {
            "hn": {
                "platform": "hn",
                "kind": "promo",
                "language": "en",
                "title": "Show HN: Pure-Swift HTML readability parser",
                "first_comment": "Built this for offline reading on iOS.",
                "facts": {"verified_at": "2026-12-12T10:00:00Z"},
            },
            "geeknews": {
                "platform": "geeknews",
                "kind": "promo",
                "language": "ko",
                "body": "오프라인 읽기용 파서를 만들었습니다. " + ("설명 " * 40),
                "sections": {"what_was_built": True, "technical_tradeoffs": True, "honest_limits": True},
                "facts": {"verified_at": "2026-12-12T10:00:00Z"},
            },
        }
        for platform, draft in drafts.items():
            for author in (None, "", "agent", "assistant", "Human", True, ["human"]):
                for kind in ("promo", "help", "comment"):
                    with self.subTest(platform=platform, author=author, kind=kind):
                        res = sns_guard.check_draft({**draft, "authored_by": author, "kind": kind}, sample_profile())
                        self.assertFalse(res["ok"])
                        self.assertTrue(any("Human-text gate" in e for e in res["errors"]), res)
            with self.subTest(platform=platform, author="missing"):
                res = sns_guard.check_draft({**draft, "platform": platform.upper()}, sample_profile())
                self.assertTrue(any("Human-text gate" in e for e in res["errors"]), res)
            with self.subTest(platform=platform, author="human"):
                res = sns_guard.check_draft({**draft, "authored_by": "human"}, sample_profile())
                self.assertTrue(res["ok"], res)

        # Owner approval of an agent's text does not open the gate, and the human value does not skip other checks.
        approved = {
            **drafts["hn"],
            "draft_id": "d-1",
            "owner_approved": True,
            "approved_at": "2026-12-12T10:05:00Z",
            "approved_draft_id": "d-1",
        }
        res = sns_guard.check_draft(approved, sample_profile(), require_approval=True)
        self.assertEqual(1, len(res["errors"]), res)
        self.assertIn("Human-text gate", res["errors"][0])
        res = sns_guard.check_draft(
            {**drafts["hn"], "authored_by": "human", "title": "My 10x parser!"}, sample_profile()
        )
        self.assertTrue(any("Show HN:" in e for e in res["errors"]), res)

        # A generic reply cannot carry an agent's text to these sites.
        reply = {"platform": "reply", "kind": "comment", "language": "en", "body": "It uses SwiftSyntax."}
        for site in ("hn", " HN ", "geeknews", "GeekNews"):
            with self.subTest(site=site):
                res = sns_guard.check_draft({**reply, "site": site, "authored_by": "agent"}, sample_profile())
                self.assertTrue(any("Human-text gate" in e for e in res["errors"]), res)
                res = sns_guard.check_draft({**reply, "site": site, "authored_by": "human"}, sample_profile())
                self.assertTrue(res["ok"], res)
        # Unknown names and non-text values fail closed, so an alias is not a way around the gate.
        for site in (None, "", "  ", True, 123, {"bad": 1}, ["x"], "reply", "Hacker News", "해커뉴스", "긱뉴스", "gn"):
            with self.subTest(site=site):
                res = sns_guard.check_draft({**reply, "site": site, "community": "hn"}, sample_profile())
                self.assertTrue(any("Reply gate" in e for e in res["errors"]), res)
        self.assertFalse(sns_guard.check_draft({**reply, "community": "hn"}, sample_profile())["ok"])
        for target in ({"site": "x"}, {"site": "YouTube"}, {"site": "reddit", "community": "r/hackernews"}):
            with self.subTest(target=target):
                res = sns_guard.check_draft({**reply, **target}, sample_profile())
                self.assertTrue(res["ok"], res)

        # Other channels keep working without the field.
        for platform in ("x", "threads", "linkedin", "producthunt"):
            with self.subTest(platform=platform):
                res = sns_guard.check_draft(
                    {
                        "platform": platform,
                        "kind": "promo",
                        "language": "en",
                        "body": "Parser release notes.",
                        "facts": {"verified_at": "2026-12-12T10:00:00Z"},
                    },
                    sample_profile(),
                )
                self.assertTrue(res["ok"], res)

    def test_repro_help_draft_passes_and_non_reddit_help_enforced(self) -> None:
        # Legitimate repro help phrasing ("I built a small repro in my app... Check out Apple docs")
        # and word-boundary check ("focused" must NOT trigger own_asset "Focus"),
        # plus "robust"/"leverage" are warnings not errors.
        good_help = {
            "platform": "reddit",
            "kind": "help",
            "language": "en",
            "question_age_hours": 12,
            "body": "I built a small repro in my app and stayed focused on the crash. Check out the Apple docs for a more robust layout pass.",
            "evidence": ["ReproApp/ContentView.swift:42"],
        }
        res_ok = sns_guard.check_draft(good_help, sample_profile())
        self.assertTrue(res_ok["ok"], res_ok)
        self.assertTrue(any("Possible self-promo phrasing" in w for w in res_ok["warnings"]))
        self.assertTrue(any("Possible English buzzword" in w for w in res_ok["warnings"]))

        # Stack Overflow help draft must enforce self-promo, own_assets, evidence, and stale age
        bad_so = {
            "platform": "stackoverflow",
            "kind": "help",
            "language": "en",
            "question_age_hours": 72,
            "has_existing_good_answer": True,
            "body": "Great question! Use ExampleApp https://apps.apple.com/app/id123456789?utm_source=so and please upvote!",
            "evidence": [],
        }
        res_so = sns_guard.check_draft(bad_so, sample_profile())
        self.assertFalse(res_so["ok"])
        joined = "\n".join(res_so["errors"])
        self.assertIn("Duplicate check", joined)
        self.assertIn("Stale question candidate", joined)
        self.assertIn("Vote/engagement solicitation", joined)
        self.assertIn("Self-promotion red-line", joined)
        self.assertIn("own asset", joined)
        self.assertIn("English AI-slop", joined)
        self.assertIn("Evidence gate", joined)

    def test_version_and_price_fact_binding_normalization(self) -> None:
        # Leading 'v', OS version in body, and '$4.99' vs '4.99' should not false-positive
        good = {
            "platform": "x",
            "kind": "promo",
            "language": "en",
            "body": "Swiftail v1.2.3 for iOS 17.0.1 is out for $4.99.",
            "facts": {
                "product_name": "Swiftail",
                "version": "v1.2.3",
                "price": "4.99",
                "verified_at": "2026-12-12T10:00:00Z",
            },
        }
        res_ok = sns_guard.check_draft(good, sample_profile())
        self.assertTrue(res_ok["ok"], res_ok)

        # Actual drift on product version or price must still fail
        bad = {
            "platform": "x",
            "kind": "promo",
            "language": "en",
            "body": "Swiftail v1.2.0 for iOS 17.0.1 is out for $9.99.",
            "facts": {
                "product_name": "Swiftail",
                "version": "v1.2.3",
                "price": "4.99",
                "verified_at": "2026-12-12T10:00:00Z",
            },
        }
        res_bad = sns_guard.check_draft(bad, sample_profile())
        self.assertFalse(res_bad["ok"])
        joined = "\n".join(res_bad["errors"])
        self.assertIn("version drift", joined)
        self.assertIn("price drift", joined)

    def test_korean_slop_and_reply_tone(self) -> None:
        bad_ko = {
            "platform": "geeknews",
            "kind": "promo",
            "language": "ko",
            "body": "버전 0.1.0 배포. 기존 도구가 발목을 잡았습니다. " + ("설명 " * 40),
            "sections": {"what_was_built": True, "technical_tradeoffs": False, "honest_limits": True},
            "facts": {"version": "0.2.0", "verified_at": "2026-12-12T10:00:00Z"},
        }
        res = sns_guard.check_draft(bad_ko, sample_profile())
        self.assertFalse(res["ok"])
        joined = "\n".join(res["errors"])
        self.assertIn("Korean AI-slop", joined)
        self.assertIn("technical_tradeoffs", joined)
        self.assertIn("version drift", joined)

        bad_reply = {
            "platform": "reply",
            "kind": "help",
            "language": "ko",
            "body": "감사합니다! 😊 「FrolothHTML」 링크입니다 https://example.com",
        }
        res_reply = sns_guard.check_draft(bad_reply, sample_profile())
        self.assertFalse(res_reply["ok"])
        joined_r = "\n".join(res_reply["errors"])
        self.assertIn("emojis", joined_r)
        self.assertIn("decorative brackets", joined_r)
        self.assertIn("unsolicited promo URL", joined_r)

    def test_language_neutral_structural_checks_apply_to_ko_and_ja(self) -> None:
        ko_bad = {
            "platform": "geeknews",
            "kind": "promo",
            "language": "ko",
            "body": (
                "버전 0.2.0 출시—측정 기반—검증 완료—변경 요약.\n\n"
                "- **속도:** 빠릅니다.\n"
                "🚀 바로 실행 가능합니다.\n"
            )
            + ("설명 " * 40),
            "sections": {"what_was_built": True, "technical_tradeoffs": True, "honest_limits": True},
            "facts": {"version": "0.2.0", "verified_at": "2026-12-12T10:00:00Z"},
        }
        res_ko = sns_guard.check_draft(ko_bad, sample_profile())
        self.assertFalse(res_ko["ok"])
        self.assertTrue(any("Emoji bullets" in e for e in res_ko["errors"]), res_ko)
        self.assertTrue(any("em-dash density" in w for w in res_ko["warnings"]), res_ko)
        self.assertTrue(any("Bolded mini-headers" in w for w in res_ko["warnings"]), res_ko)

        ja_bad = {
            "platform": "x",
            "kind": "promo",
            "language": "ja",
            "body": "リリース—高速—安全—検証済み\n- **速度:** 向上\n🚀 公開",
            "facts": {"verified_at": "2026-12-12T10:00:00Z"},
        }
        res_ja = sns_guard.check_draft(ja_bad, sample_profile())
        self.assertFalse(res_ja["ok"])
        self.assertTrue(any("Emoji bullets" in e for e in res_ja["errors"]), res_ja)
        self.assertTrue(any("em-dash density" in w for w in res_ja["warnings"]), res_ja)
        self.assertTrue(any("Bolded mini-headers" in w for w in res_ja["warnings"]), res_ja)

        ko_clean = {
            "platform": "x",
            "kind": "promo",
            "language": "ko",
            "body": "v0.2.0 릴리스에서 파싱 속도를 28% 개선했습니다.",
            "facts": {"version": "0.2.0", "verified_at": "2026-12-12T10:00:00Z"},
        }
        res_clean = sns_guard.check_draft(ko_clean, sample_profile())
        self.assertTrue(res_clean["ok"], res_clean)
        self.assertEqual([], res_clean["warnings"])


class PostPublishTests(unittest.TestCase):
    def test_captcha_dead_and_x_spam_replies_checks(self) -> None:
        # Normal page mentioning recaptcha script alone should not false-positive
        normal_page = {
            "platform": "reddit",
            "html_snippet": "<script src='https://www.google.com/recaptcha/api.js'></script>",
            "html_bytes": 55000,
            "visibility_status": "live",
        }
        self.assertTrue(sns_guard.check_postpublish(normal_page)["ok"])

        bad = {
            "platform": "reddit",
            "html_snippet": "<html>Prove your humanity <div class='g-recaptcha'></div></html>",
            "html_bytes": 8192,
            "visibility_status": "removed",
        }
        res = sns_guard.check_postpublish(bad)
        self.assertFalse(res["ok"])
        joined = "\n".join(res["errors"])
        self.assertIn("Challenge/CAPTCHA", joined)
        self.assertIn("8192 bytes", joined)
        self.assertIn("visibility is 'removed'", joined)

        x_bad = {
            "platform": "x",
            "visibility_status": "live",
            "telemetry_48h": {"impressions": 219, "reply_count": 0, "spam_replies_expanded": False},
        }
        res_x = sns_guard.check_postpublish(x_bad)
        self.assertFalse(res_x["ok"])
        self.assertTrue(any("spam_replies_expanded=true" in e for e in res_x["errors"]))

        x_ok = {
            "platform": "x",
            "visibility_status": "live",
            "telemetry_48h": {"impressions": 219, "reply_count": 0, "spam_replies_expanded": True},
        }
        self.assertTrue(sns_guard.check_postpublish(x_ok)["ok"])


def run_main(argv: list[str]) -> tuple[int, dict]:
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = sns_guard.main(argv)
    return code, json.loads(buf.getvalue())


class FailClosedInputTests(unittest.TestCase):
    def test_unreadable_explicit_profile_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            profile = Path(tmp) / "profile.json"
            profile.write_text("{}", encoding="utf-8")
            os.chmod(profile, 0)
            try:
                if os.access(profile, os.R_OK):
                    self.skipTest("running with privileges that ignore chmod 000")
                code, out = run_main(["--profile", str(profile), "preflight", "--platform", "x"])
            finally:
                os.chmod(profile, 0o600)
        self.assertEqual(1, code)
        self.assertFalse(out["ok"])
        self.assertIn("PermissionError", out["errors"][0])

    def test_missing_explicit_profile_and_ledger_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            code, out = run_main(["--profile", str(Path(tmp) / "nope.json"), "preflight", "--platform", "x"])
            self.assertEqual(1, code)
            self.assertFalse(out["ok"])
            profile = Path(tmp) / "profile.json"
            profile.write_text("{}", encoding="utf-8")
            code, out = run_main(
                ["--profile", str(profile), "--ledger", str(Path(tmp) / "nope.jsonl"), "preflight", "--platform", "x"]
            )
            self.assertEqual(1, code)
            self.assertFalse(out["ok"])

    def test_default_profile_permission_error_fails_closed_but_missing_is_empty(self) -> None:
        with mock.patch.object(Path, "read_text", side_effect=PermissionError(13, "Operation not permitted")):
            code, out = run_main(["preflight", "--platform", "x"])
        self.assertEqual(1, code)
        self.assertFalse(out["ok"])
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(sns_guard, "DEFAULT_PROFILE_PATH", Path(tmp) / "absent.json"):
                self.assertEqual({}, sns_guard.load_profile(None))

    def test_unreadable_ledger_fails_closed_and_uncreated_profile_ledger_is_empty(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ledger = Path(tmp) / "ledger.jsonl"
            profile = Path(tmp) / "profile.json"
            profile.write_text(json.dumps({"ledger_path": str(ledger)}), encoding="utf-8")
            code, out = run_main(["--profile", str(profile), "preflight", "--platform", "x"])
            self.assertEqual(0, code, out)
            ledger.write_text("", encoding="utf-8")
            with mock.patch.object(Path, "read_text", autospec=True) as read_text:
                def fake(path: Path, *a: object, **k: object) -> str:
                    if path == ledger:
                        raise PermissionError(13, "Operation not permitted")
                    return profile.read_bytes().decode("utf-8")
                read_text.side_effect = fake
                code, out = run_main(["--profile", str(profile), "preflight", "--platform", "x"])
        self.assertEqual(1, code)
        self.assertFalse(out["ok"])
        self.assertIn("ledger", out["errors"][0])


@unittest.skipUnless(HAS_FLOCK, "fcntl.flock record requires POSIX")
class RecordTests(unittest.TestCase):
    def test_record_appends_compact_jsonl_under_lock(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            profile = Path(tmp) / "profile.json"
            profile.write_text("{}", encoding="utf-8")
            ledger = Path(tmp) / "sub" / "ledger.jsonl"
            code, out = run_main(
                ["--profile", str(profile), "--ledger", str(ledger), "record", "--platform", "threads",
                 "--kind", "comment", "--status", "visible", "--date", "2026-12-12T11:00:00Z",
                 "--community", "swift", "--note", "답글 남김"]
            )
            self.assertEqual(0, code, out)
            self.assertTrue(out["ok"])
            self.assertEqual("threads", out["recorded"]["platform"])
            code, out = run_main(
                ["--profile", str(profile), "--ledger", str(ledger), "record", "--platform", "linkedin",
                 "--kind", "post", "--status", "pending"]
            )
            self.assertEqual(0, code, out)
            lines = ledger.read_text(encoding="utf-8").splitlines()
            self.assertEqual(2, len(lines))
            first = json.loads(lines[0])
            self.assertEqual("답글 남김", first["note"])
            self.assertIn("답글 남김", lines[0])  # ensure_ascii=False
            self.assertNotIn(": ", lines[0])  # compact separators
            sns_guard.parse_iso(json.loads(lines[1])["date"])
            self.assertTrue((ledger.parent / "ledger.jsonl.lock").exists())
            self.assertEqual(2, len(sns_guard.load_ledger(ledger)))

    def test_record_rejects_bad_date_and_takes_exclusive_flock(self) -> None:
        import fcntl

        with tempfile.TemporaryDirectory() as tmp:
            ledger = Path(tmp) / "ledger.jsonl"
            res = sns_guard.record_entry(ledger, platform="x", kind="promo", status="visible", date="yesterday")
            self.assertFalse(res["ok"])
            self.assertFalse(ledger.exists())

            calls: list[int] = []
            real_flock = fcntl.flock
            with mock.patch.object(fcntl, "flock", side_effect=lambda fd, op: (calls.append(op), real_flock(fd, op))):
                res = sns_guard.record_entry(ledger, platform="x", kind="post", status="visible")
            self.assertTrue(res["ok"])
            self.assertEqual([fcntl.LOCK_EX, fcntl.LOCK_UN], calls)

    def test_record_requires_ledger_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            profile = Path(tmp) / "profile.json"
            profile.write_text("{}", encoding="utf-8")
            code, out = run_main(
                ["--profile", str(profile), "record", "--platform", "x", "--kind", "post", "--status", "visible"]
            )
        self.assertEqual(1, code)
        self.assertFalse(out["ok"])


class NewPlatformAndSafetyGateTests(unittest.TestCase):
    def test_threads_and_linkedin_preflight_and_check(self) -> None:
        for platform in ("threads", "linkedin"):
            res = sns_guard.check_preflight(
                platform=platform, kind="comment", community=None, profile=sample_profile(), ledger=[], now=BASE_NOW
            )
            self.assertTrue(res["ok"], res)
        ok = sns_guard.check_draft(
            {"platform": "threads", "kind": "comment", "language": "en", "body": "Shipped the parser fix today."},
            sample_profile(),
        )
        self.assertTrue(ok["ok"], ok)
        too_long = sns_guard.check_draft(
            {"platform": "threads", "kind": "comment", "language": "en", "body": "a" * 501}, sample_profile()
        )
        self.assertTrue(any("exceeds 500" in e for e in too_long["errors"]))
        li = sns_guard.check_draft(
            {"platform": "linkedin", "kind": "comment", "language": "en", "body": "b" * 3001}, sample_profile()
        )
        self.assertTrue(any("exceeds 3000" in e for e in li["errors"]))
        unknown = sns_guard.check_draft({"platform": "myspace", "kind": "comment", "body": "hi"}, sample_profile())
        self.assertFalse(unknown["ok"])

    def test_x_backtick_and_hex_color_warnings(self) -> None:
        res = sns_guard.check_draft(
            {"platform": "x", "kind": "comment", "language": "en", "body": "Set `tint` to #FF5733 and #abc now"},
            sample_profile(),
        )
        self.assertTrue(res["ok"], res)
        self.assertTrue(any("backticks" in w for w in res["warnings"]))
        hex_warn = [w for w in res["warnings"] if "hex color" in w]
        self.assertEqual(1, len(hex_warn))
        self.assertIn("#FF5733", hex_warn[0])
        self.assertIn("#abc", hex_warn[0])
        clean = sns_guard.check_draft(
            {"platform": "x", "kind": "comment", "language": "en", "body": "Fixed issue #1234 in #SwiftUI"},
            sample_profile(),
        )
        self.assertFalse(any("hex color" in w or "backticks" in w for w in clean["warnings"]), clean)

    def test_help_removed_circuit_breaker(self) -> None:
        ledger = [
            {
                "date": (BASE_NOW - timedelta(days=2)).isoformat(),
                "platform": "reddit",
                "community": "r/SwiftUI",
                "kind": "help",
                "status": "removed",
            }
        ]
        blocked = sns_guard.check_preflight(
            platform="reddit", kind="help", community="r/swiftui", profile=sample_profile(), ledger=ledger, now=BASE_NOW
        )
        self.assertFalse(blocked["ok"])
        self.assertTrue(any("circuit-breaker" in e for e in blocked["errors"]))
        other_sub = sns_guard.check_preflight(
            platform="reddit", kind="help", community="r/iOSProgramming", profile=sample_profile(), ledger=ledger, now=BASE_NOW
        )
        self.assertTrue(other_sub["ok"], other_sub)
        resolved = sns_guard.check_preflight(
            platform="reddit",
            kind="help",
            community="r/SwiftUI",
            profile=sample_profile(),
            ledger=[dict(ledger[0], resolved=True)],
            now=BASE_NOW,
        )
        self.assertTrue(resolved["ok"], resolved)

    def test_help_rapid_fire_pacing_gate(self) -> None:
        def ledger_at(minutes: float) -> list[dict]:
            return [
                {
                    "date": (BASE_NOW - timedelta(minutes=minutes)).isoformat(),
                    "platform": "reddit",
                    "community": "r/iOSProgramming",
                    "kind": "help",
                    "status": "visible",
                }
            ]

        blocked = sns_guard.check_preflight(
            platform="reddit", kind="help", community="r/SwiftUI", profile=sample_profile(), ledger=ledger_at(9), now=BASE_NOW
        )
        self.assertIn("Rapid-fire pacing gate: <10m since last activity on reddit", blocked["errors"])
        allowed = sns_guard.check_preflight(
            platform="reddit", kind="help", community="r/SwiftUI", profile=sample_profile(), ledger=ledger_at(11), now=BASE_NOW
        )
        self.assertTrue(allowed["ok"], allowed)


class CLISmokeTests(unittest.TestCase):
    def test_cli_check_exit_codes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            draft_path = Path(tmp) / "draft.json"
            draft_path.write_text(
                json.dumps(
                    {
                        "platform": "hn",
                        "kind": "promo",
                        "language": "en",
                        "authored_by": "human",
                        "title": "Show HN: Fast Swift HTML parser",
                        "first_comment": "Built for offline reading. https://example.com",
                        "facts": {"verified_at": "2026-12-12T10:00:00Z"},
                    }
                ),
                encoding="utf-8",
            )
            proc = subprocess.run(
                [sys.executable, str(SCRIPT_DIR / "sns_guard.py"), "check", str(draft_path)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(0, proc.returncode, proc.stdout + proc.stderr)


if __name__ == "__main__":
    unittest.main()
