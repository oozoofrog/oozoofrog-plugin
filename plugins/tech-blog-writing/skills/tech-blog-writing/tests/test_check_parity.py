"""Tests for scripts/check_parity.py on synthetic posts and on the shipped example."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SCRIPT = SKILL / "scripts" / "check_parity.py"
EXAMPLES = SKILL / "examples" / "mac-pilot-token-diet"

KO = """---
title: 제목
lang: ko
---

## 결과

문서는 110,529자에서 76,528자로 줄었습니다(−30.8%). 날짜는 2026년 12월 3일입니다.

1. 첫째 단계는 `tree: "full"`을 씁니다.

```sh
git show 82b1779:CHANGELOG.md | wc -m
```

[릴리스](https://example.com/releases/1.9.0#notes)를 보세요.

## 한계

버전은 1.9.0입니다.
"""

EN = """---
title: Title
lang: en
---

## Result

The docs shrank from 110,529 to 76,528 characters (−30.8%). The date is 2026-12-03.

1. The first step uses `tree: "full"`.

```sh
git show 82b1779:CHANGELOG.md | wc -m
```

See the [release](https://example.com/releases/1.9.0#other-anchor).

## Limits

The version is 1.9.0.
"""


def run(first: str, second: str) -> subprocess.CompletedProcess[str]:
    with tempfile.TemporaryDirectory() as directory:
        a, b = Path(directory, "a.md"), Path(directory, "b.md")
        a.write_text(first, encoding="utf-8")
        b.write_text(second, encoding="utf-8")
        return subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), str(a), str(b)],
                              capture_output=True, text=True)


class ParityTests(unittest.TestCase):
    def test_matching_posts_pass(self) -> None:
        result = run(KO, EN)
        self.assertEqual(0, result.returncode, result.stdout)

    def test_changed_number_is_reported_both_ways(self) -> None:
        result = run(KO, EN.replace("76,528", "76,258"))
        self.assertEqual(1, result.returncode)
        self.assertIn("number only in a.md: 76528", result.stdout)
        self.assertIn("number only in b.md: 76258", result.stdout)

    def test_changed_code_block_and_inline_code(self) -> None:
        result = run(KO, EN.replace("wc -m", "wc -c").replace('tree: "full"', 'tree: "all"'))
        self.assertEqual(1, result.returncode)
        self.assertIn("code block 1 differs", result.stdout)
        self.assertIn("inline code only in a.md", result.stdout)

    def test_missing_code_block_is_reported(self) -> None:
        result = run(KO, EN.split("```sh")[0] + "See the [release](https://example.com/releases/1.9.0).\n\n## Limits\n\nThe version is 1.9.0.\n")
        self.assertEqual(1, result.returncode)
        self.assertIn("code block count differs: 1 in a.md, 0 in b.md", result.stdout)

    def test_link_target_difference_ignores_anchor_only(self) -> None:
        self.assertEqual(0, run(KO, EN).returncode)
        result = run(KO, EN.replace("example.com/releases", "example.com/other"))
        self.assertEqual(1, result.returncode)
        self.assertIn("link only in a.md: https://example.com/releases/1.9.0", result.stdout)

    def test_heading_count_difference(self) -> None:
        result = run(KO, EN + "\n## Extra\n\nText.\n")
        self.assertEqual(1, result.returncode)
        self.assertIn("second-level heading count differs: 2 in a.md, 3 in b.md", result.stdout)

    def test_numbers_in_link_text_count_and_list_markers_do_not(self) -> None:
        ko = "## A\n\n1. 항목\n2. 항목\n\n[Mac Pilot 1.9.0](https://example.com)\n"
        self.assertEqual(0, run(ko, "## A\n\n- item\n\n[Mac Pilot 1.9.0](https://example.com)\n").returncode)
        result = run(ko, "## A\n\n- item\n\n[Mac Pilot](https://example.com)\n")
        self.assertIn("number only in a.md: 1.9.0", result.stdout)

    def test_number_forms(self) -> None:
        self.assertEqual(0, run("## A\n\n2026-12-03, 0.5, 21,714\n", "## A\n\n2026년 12월 3일, 0.5, 21714\n").returncode)
        self.assertEqual(1, run("## A\n\n1,2,3\n", "## A\n\n123\n").returncode)

    def test_table_rows_are_compared_cell_by_cell(self) -> None:
        ko = "## A\n\n| 항목 | 전 | 후 |\n|---|---|---|\n| 앱 | 45,805자 | 7,425자 |\n| 브라우저 | 45,805자 | 6,172자 |\n"
        en = "## A\n\n| Item | Before | After |\n|---|---|---|\n| Apps | 45,805 chars | 7,425 chars |\n| Browser | 45,805 chars | 6,172 chars |\n"
        self.assertEqual(0, run(ko, en).returncode)
        swapped_cells = en.replace("45,805 chars | 7,425 chars", "7,425 chars | 45,805 chars")
        self.assertIn("table row 1 numbers differ", run(ko, swapped_cells).stdout)
        permuted = en.replace("7,425 chars", "TMP").replace("6,172 chars", "7,425 chars").replace("TMP", "6,172 chars")
        result = run(ko, permuted)
        self.assertEqual(1, result.returncode)
        self.assertIn("table row 1 numbers differ", result.stdout)
        self.assertIn("table row 2 numbers differ", result.stdout)

    def test_bare_urls_are_compared(self) -> None:
        ko = "## A\n\n자세한 내용은 https://example.com/a 에 있습니다.\n"
        self.assertEqual(0, run(ko, "## A\n\nDetails: https://example.com/a.\n").returncode)
        result = run(ko, "## A\n\nDetails: https://example.com/b.\n")
        self.assertEqual(1, result.returncode)
        self.assertIn("link only in a.md: https://example.com/a", result.stdout)

    def test_fences_inside_lists_and_quotes(self) -> None:
        ko = "## A\n\n1. 실행합니다.\n\n    ```sh\n    git show HEAD | wc -m\n    ```\n"
        self.assertEqual(0, run(ko, "## A\n\n1. Run it.\n\n   ```sh\n   git show HEAD | wc -m\n   ```\n").returncode)
        changed = run(ko, "## A\n\n1. Run it.\n\n   ```sh\n   git show HEAD | wc -c\n   ```\n")
        self.assertIn("code block 1 differs", changed.stdout)
        quoted = "## A\n\n> ```sh\n> ls\n> ```\n"
        self.assertEqual(0, run(quoted, quoted).returncode)
        self.assertIn("code block 1 differs", run(quoted, quoted.replace("ls", "ls -la")).stdout)

    def test_closing_fence_cannot_carry_an_info_string(self) -> None:
        ko = "## A\n\n```md\n```sh\nls\n```\n```\n"
        result = run(ko, ko.replace("\nls\n", "\nls -la\n"))
        self.assertEqual(1, result.returncode)
        self.assertIn("code block 1 differs", result.stdout)

    def test_footnotes_keep_their_numbers_and_are_not_links(self) -> None:
        ko = "## A\n\n주석[^1]입니다.\n\n[^1]: M1에서 12ms를 쟀습니다.\n"
        self.assertEqual(0, run(ko, "## A\n\nA note[^1].\n\n[^1]: Measured 12ms on M1.\n").returncode)
        result = run(ko, "## A\n\nA note[^1].\n\n[^1]: Measured 99ms on M1.\n")
        self.assertEqual(1, result.returncode)
        self.assertIn("number only in a.md: 12", result.stdout)

    def test_front_matter_variants_and_comments_are_ignored(self) -> None:
        body = "## A\n\n21,714자입니다.\n"
        for front in ("\ufeff---\ntitle: 토큰 57.6%\n---\n\n", "+++\ntitle = \"토큰 57.6%\"\n+++\n\n"):
            self.assertEqual(0, run(front + body, "## A\n\n21,714 characters.\n").returncode)
        self.assertEqual(0, run(body + "<!-- TODO 99 -->\n", "## A\n\n21,714 characters.\n").returncode)

    def test_indented_list_markers_are_ignored(self) -> None:
        ko = "## A\n\n- 단계\n    1. 하나\n    2. 둘\n"
        self.assertEqual(0, run(ko, "## A\n\n- Step\n  - one\n  - two\n").returncode)

    def test_triple_backtick_span_at_line_start_is_not_a_fence(self) -> None:
        ko = "```x``` 는 12 입니다\n\n나머지 3\n\n## B\n\n끝 4\n"
        en = "```x``` is 12\n\nrest 3\n\n## B\n\nend 4\n"
        self.assertEqual(0, run(ko, en).returncode)

    def test_a_value_moved_to_another_cell_fails(self) -> None:
        ko = "## A\n\n| 항목 | 전 | 후 |\n|---|---|---|\n| 앱 | 42 | — |\n"
        self.assertEqual(0, run(ko, "## A\n\n| Item | Before | After |\n|---|---|---|\n| App | 42 | — |\n").returncode)
        result = run(ko, "## A\n\n| Item | Before | After |\n|---|---|---|\n| App | — | 42 |\n")
        self.assertEqual(1, result.returncode)
        self.assertIn("table row 1 numbers differ: | - | 42 | - | in a.md, | - | - | 42 | in b.md", result.stdout)

    def test_inline_code_numbers_in_cells_are_compared(self) -> None:
        ko = "## A\n\n| 키 | 전 | 후 |\n|---|---|---|\n| `size` | `16` | `64` |\n"
        result = run(ko, ko.replace("`16` | `64`", "`64` | `16`"))
        self.assertEqual(1, result.returncode)
        self.assertIn("table row 1 numbers differ", result.stdout)

    def test_link_destination_with_parentheses(self) -> None:
        ko = "## A\n\n[안내](api/foo(bar)/stable)\n"
        self.assertEqual(0, run(ko, "## A\n\n[Guide](api/foo(bar)/stable)\n").returncode)
        result = run(ko, "## A\n\n[Guide](api/foo(bar)/deprecated)\n")
        self.assertEqual(1, result.returncode)
        self.assertIn("link only in b.md: api/foo(bar)/deprecated", result.stdout)

    def test_reference_links_resolve_through_the_label_used(self) -> None:
        defs = "\n[stable]: https://example.com/stable\n[beta]: https://example.com/beta\n"
        ko = "## A\n\n[설치][stable]를 보세요.\n" + defs
        self.assertEqual(0, run(ko, "## A\n\nSee [Install][stable].\n" + defs).returncode)
        result = run(ko, "## A\n\nSee [Install][beta].\n" + defs)
        self.assertEqual(1, result.returncode)
        self.assertIn("link only in a.md: https://example.com/stable", result.stdout)
        renamed = "## A\n\nSee [Install][guide].\n\n[guide]: https://example.com/stable\n"
        self.assertEqual(0, run("## A\n\n[설치][r1]를 보세요.\n\n[r1]: https://example.com/stable\n", renamed).returncode)

    def test_indented_heading_counts(self) -> None:
        ko = "  ## 결과\n\n본문.\n"
        self.assertEqual(0, run(ko, "## Result\n\nBody.\n").returncode)
        self.assertIn("second-level heading count differs", run(ko, "Body.\n").stdout)

    def test_code_trailing_space_is_compared(self) -> None:
        ko = "## A\n\n```py\ntext = \"\"\"a \nb\"\"\"\n```\n"
        result = run(ko, ko.replace("a \n", "a\n"))
        self.assertEqual(1, result.returncode)
        self.assertIn("code block 1 differs", result.stdout)

    def test_unreadable_file_and_usage_exit_with_2(self) -> None:
        missing = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), "/nonexistent/a.md", "/nonexistent/b.md"],
                                 capture_output=True, text=True)
        self.assertEqual(2, missing.returncode)
        usage = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT)], capture_output=True, text=True)
        self.assertEqual(2, usage.returncode)

    def test_shipped_example_pair_passes(self) -> None:
        result = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT),
                                 str(EXAMPLES / "post.ko.md"), str(EXAMPLES / "post.en.md")],
                                capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stdout)


if __name__ == "__main__":
    unittest.main()
