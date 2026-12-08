"""Unit and CLI tests for unslop_lint.py across all 24 canonical locale tags."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parents[1] / "scripts" / "unslop_lint.py"
sys.path.insert(0, str(SCRIPT_PATH.parent))

import unslop_lint  # noqa: E402


class LanguageDetectionTests(unittest.TestCase):
    def test_auto_detects_all_primary_locales(self) -> None:
        samples: list[tuple[str, str]] = [
            ("en", "The cache invalidation pass runs before tests start and checks the modified files."),
            ("ko", "이 변경은 캐시 무효화 순서를 수정하고 단위 테스트에서 경계 조건을 검증합니다."),
            ("ja", "この変更ではキャッシュの無効化手順を見直し、単体テストで境界条件を確認します。"),
            ("zh-CN", "这次改动优化了缓存失效逻辑，并在单元测试中验证了边界条件。"),
            ("zh-TW", "這次改動調整了系統快取預設值，並在單元測試中驗證邊界條件與軟體行為。"),
            ("de", "Diese Änderung prüft die Zwischenspeicherung und verhindert unnötige Schreibvorgänge für Nutzer."),
            ("fr", "Cette modification vérifie le cache local et évite les appels réseau dans les tests."),
            ("es", "Este cambio corrige la validación del sistema y mantiene los resultados anteriores."),
            ("pt-BR", "Esta alteração corrige a validação no arquivo de configuração e mantém você no controle."),
            ("pt-PT", "Esta alteração corrige a validação no ficheiro de configuração do utilizador no ecrã."),
            ("it", "Questa modifica aggiorna il controllo della configurazione per evitare errori nella build."),
            ("ru", "Это изменение исправляет проверку кэша и сохраняет результаты локальных тестов."),
            ("pl", "Ta zmiana poprawia sprawdzanie pamięci podręcznej oraz zachowuje wszystkie dotychczasowe testy."),
            ("nl", "Deze wijziging verbetert de controle van het systeem en voorkomt fouten voor deze build."),
            ("sv", "Den här ändringen förbättrar kontrollen av systemet och bevarar alla befintliga tester."),
            ("ar", "يقوم هذا التحديث بإصلاح التحقق من الذاكرة المؤقتة ويحافظ على نتائج الاختبارات."),
            ("fa", "این تغییر بررسی حافظه نهان را اصلاح می‌کند و نتیجه‌های آزمون را حفظ می‌نماید."),
            ("he", "שינוי זה מתקן את בדיקת המטמון ושומר על התוצאות הקיימות בבדיקות."),
            ("tr", "Bu değişiklik önbellek doğrulamasını düzeltir ve mevcut test sonuçları için tutarlılık sağlar."),
            ("hi", "यह बदलाव कैश जांच को सुधारता है और सभी मौजूदा परीक्षणों के परिणाम सुरक्षित रखता है।"),
            ("id", "Perubahan ini memperbaiki pemeriksaan tembolok dan menjaga semua hasil pengujian tetap konsisten."),
            ("vi", "Thay đổi này sửa lỗi kiểm tra bộ nhớ đệm và giữ nguyên kết quả của các bài kiểm tra."),
            ("th", "การเปลี่ยนแปลงนี้ช่วยแก้ไขการตรวจสอบแคชและรักษาผลลัพธ์ของการทดสอบทั้งหมดให้ถูกต้อง"),
        ]
        for expected, text in samples:
            with self.subTest(expected=expected):
                report = unslop_lint.lint_text(text, lang="auto")
                self.assertEqual(expected, report["detected_locale"], report)
                self.assertEqual(expected, report["locale"], report)

    def test_de_ch_is_compatible_with_de_detection_for_expected_lang(self) -> None:
        text = "Diese Messung prüft den Speicherverbrauch und vermeidet unnötige Kopien."
        report = unslop_lint.lint_text(text, lang="de-CH", expected_lang="de-CH")
        rule_ids = {f["rule_id"] for f in report["findings"]}
        self.assertNotIn("T1_LANGUAGE_OVERRIDE", rule_ids)

    def test_mixed_script_dominance_keeps_english_guide_en_and_short_ko_pr_ko(self) -> None:
        en_guide = (
            "This specification defines the normalization pass across scripts and explains "
            "each configuration rule for maintainers who review pull requests. When citing brief "
            "foreign examples such as 한편 or ВП:Конечно or 此外, keep the primary document locale in English."
        )
        en_report = unslop_lint.lint_text(en_guide, lang="auto")
        self.assertEqual("en", en_report["detected_locale"], en_report)
        self.assertEqual("high", en_report["locale_confidence"], en_report)

        ko_pr = "## Summary\n## Test plan\n캐시 무효화 순서를 수정했습니다.\n"
        ko_report = unslop_lint.lint_text(ko_pr, lang="auto", medium="pr")
        self.assertEqual("ko", ko_report["detected_locale"], ko_report)
        self.assertIn("T1_PR_ENGLISH_HEADING_LEAK", {f["rule_id"] for f in ko_report["findings"]})


class MaskingAndTier1Tests(unittest.TestCase):
    def test_masks_frontmatter_code_urls_and_pr_quotes_with_exact_lines(self) -> None:
        doc = (
            "---\n"
            "name: demo\n"
            "description: delve into crucial landscape\n"
            "---\n"
            "Line five introduces the module.\n\n"
            "> Great question! Hope this helps!\n\n"
            "```python\n"
            "# Great question! Not just fast, but revolutionary delve\n"
            "```\n\n"
            "See `delve` at https://example.com/I-hope-this-helps for details.\n\n"
            "- [x] Emoji check on line 16:\n"
            "- 🚀 Fast startup.\n"
        )
        report = unslop_lint.lint_text(doc, lang="en", medium="pr")
        findings = report["findings"]
        self.assertEqual(["T1_EMOJI_BULLET"], [f["rule_id"] for f in findings])
        self.assertEqual(16, findings[0]["line"])

    def test_tier1_sycophancy_chatbot_bold_colon_trailer_pr_leaks_and_bloat(self) -> None:
        ko_pr = (
            "좋은 지적입니다!\n\n"
            "## Summary\n"
            "- **Speed:** Speed is faster.\n"
            "- **Memory:** Memory is lower.\n"
            "- **Safety:** Safety is improved.\n\n"
            + ("설명 문장을 길게 늘여 씁니다. " * 40)
            + "\n도움이 되셨기를 바랍니다.\n"
            "<!-- Generated with Claude Code -->\n"
        )
        report = unslop_lint.lint_text(ko_pr, lang="auto", medium="pr", diff_chars=90)
        rule_ids = {f["rule_id"] for f in report["findings"]}
        self.assertIn("T1_SYCOPHANCY_OPENER", rule_ids)
        self.assertIn("T1_PR_ENGLISH_HEADING_LEAK", rule_ids)
        self.assertIn("T1_BOLD_COLON_BULLET", rule_ids)
        self.assertIn("T1_PR_BLOAT", rule_ids)
        self.assertIn("T1_CHATBOT_RESIDUE", rule_ids)
        self.assertIn("T1_AGENT_TRAILER", rule_ids)
        self.assertFalse(report["ok"])

    def test_expected_lang_catches_korean_override_on_japanese_prompt(self) -> None:
        reply = "네, 일본어 대신 한국어로 답변드리겠습니다. 이 설정은 문제를 일으키지 않습니다."
        report = unslop_lint.lint_text(reply, lang="auto", medium="reply", expected_lang="ja")
        self.assertEqual("ko", report["detected_locale"])
        self.assertIn("T1_LANGUAGE_OVERRIDE", {f["rule_id"] for f in report["findings"]})
        self.assertFalse(report["ok"])

    def test_self_explanatory_meta_info_rules_and_false_positive_guards(self) -> None:
        ko_blog = (
            "요청하신 톤에 맞춰 작성했습니다.\n\n"
            "> 작성일: 2026-12-08 · 읽는 시간: 약 5분 · 대상 독자: 시니어 개발자\n\n"
            "## 핵심 요약\n\n"
            "지금부터 차근차근 살펴보겠습니다. 캐시 구조를 설명합니다.\n\n"
            "[여기에 아키텍처 이미지 삽입]\n\n"
            "## 수정 내역\n"
        )
        ko_report = unslop_lint.lint_text(ko_blog, lang="ko", medium="blog")
        by_rule = {f["rule_id"]: f["severity"] for f in ko_report["findings"]}
        self.assertEqual("error", by_rule.get("T1_META_PREAMBLE_WRAPPER"), ko_report)
        self.assertEqual("error", by_rule.get("T1_SELF_EXPLANATORY_META_BLOCK"), ko_report)
        self.assertEqual("error", by_rule.get("T1_META_FRAMING_LABEL"), ko_report)
        self.assertEqual("error", by_rule.get("T1_META_PLACEHOLDER"), ko_report)
        self.assertFalse(ko_report["ok"])

        en_docs = (
            "Here is the revised version:\n\n"
            "Estimated reading time: 4 min\n"
            "Target audience: iOS developers\n\n"
            "## TL;DR\n\n"
            "The parser runs in 12 ms. [Insert benchmark chart here] (approx. 400 words)\n"
        )
        en_report = unslop_lint.lint_text(en_docs, lang="en", medium="docs")
        en_by_rule = {f["rule_id"]: f["severity"] for f in en_report["findings"]}
        self.assertEqual("error", en_by_rule.get("T1_META_PREAMBLE_WRAPPER"), en_report)
        self.assertEqual("warning", en_by_rule.get("T1_SELF_EXPLANATORY_META_BLOCK"), en_report)
        self.assertEqual("warning", en_by_rule.get("T1_META_FRAMING_LABEL"), en_report)
        self.assertEqual("error", en_by_rule.get("T1_META_PLACEHOLDER"), en_report)

        multilingual_wrappers = [
            ("ja", "ご要望に沿って作成しました。\n読了時間: 3分\n[ここに図を挿入]\n"),
            ("zh-TW", "以下是根據您的要求修改後的版本：\n預計閱讀時間：4分鐘\n[在此插入架構圖]\n"),
            ("de", "Hier ist die überarbeitete Fassung:\nLesezeit: 4 Minuten\n"),
            ("fr", "Voici la version révisée :\nTemps de lecture : 3 min\n"),
        ]
        for loc, sample in multilingual_wrappers:
            with self.subTest(loc=loc):
                rep = unslop_lint.lint_text(sample, lang=loc, medium="blog")
                rules = {f["rule_id"] for f in rep["findings"]}
                self.assertIn("T1_META_PREAMBLE_WRAPPER", rules, rep)
                self.assertIn("T1_SELF_EXPLANATORY_META_BLOCK", rules, rep)

        # Standard technical metadata keys and masked code examples must NOT false-positive.
        clean_tech = (
            "Purpose: measure cache eviction latency.\n"
            "Scope: parser and storage layers.\n"
            "Status: verified on Python 3.12.\n"
            "Version: 0.2.0\n\n"
            "Use `[TODO: fill]` only in code templates:\n\n"
            "```md\n"
            "Estimated reading time: 5 min\n"
            "Here is the revised draft:\n"
            "```\n"
        )
        clean_report = unslop_lint.lint_text(clean_tech, lang="en", medium="docs")
        self.assertEqual([], clean_report["findings"], clean_report)
        self.assertTrue(clean_report["ok"])


class Tier2LocaleTests(unittest.TestCase):
    def test_en_curly_quotes_and_em_dash_density(self) -> None:
        text = "The “parser” runs—fast—and cleanly—today in docs."
        report = unslop_lint.lint_text(text, lang="en", medium="docs")
        rule_ids = {f["rule_id"] for f in report["findings"]}
        self.assertIn("T2_EN_CURLY_QUOTES", rule_ids)
        self.assertIn("T2_EM_DASH_DENSITY", rule_ids)

    def test_ko_register_mix_and_corner_brackets_without_polite_imperative_false_positive(self) -> None:
        clean_tech = "설치를 확인하세요. 다음 명령은 캐시 상태를 검증합니다."
        clean_report = unslop_lint.lint_text(clean_tech, lang="ko", medium="docs")
        self.assertNotIn("T2_KO_REGISTER_MIX", {f["rule_id"] for f in clean_report["findings"]})

        mixed = "첫 단계는 파일을 엽니다. 다음 단계는 참 편해요! 「테스트」를 확인하세요."
        mixed_report = unslop_lint.lint_text(mixed, lang="ko", medium="reply")
        rule_ids = {f["rule_id"] for f in mixed_report["findings"]}
        self.assertIn("T2_KO_REGISTER_MIX", rule_ids)
        self.assertIn("T2_KO_CORNER_BRACKETS", rule_ids)

    def test_ja_and_zh_orthotypography(self) -> None:
        ja_text = "この機能は高速です! 然し、互換性を維持する必要があります。"
        ja_rules = {f["rule_id"] for f in unslop_lint.lint_text(ja_text, lang="ja")["findings"]}
        self.assertIn("T2_JA_HALFWIDTH_PUNCT", ja_rules)
        self.assertIn("T2_JA_RARE_KANJI_CONJ", ja_rules)

        tw_text = "這個軟件需要在服務器上查看代碼,並檢查默認設定。"
        tw_report = unslop_lint.lint_text(tw_text, lang="zh-TW")
        tw_rules = {f["rule_id"] for f in tw_report["findings"]}
        self.assertIn("T2_ZHTW_MAINLAND_TERM", tw_rules)
        self.assertIn("T2_ZH_HALFWIDTH_PUNCT", tw_rules)
        self.assertFalse(tw_report["ok"])

    def test_de_fr_es_pt_ru_european_rules(self) -> None:
        de_text = "Das System—schnell gebaut—hilft Ihnen und dir bei der Arbeit."
        de_rules = {f["rule_id"] for f in unslop_lint.lint_text(de_text, lang="de")["findings"]}
        self.assertIn("T2_DE_UNSPACED_EM_DASH", de_rules)
        self.assertIn("T2_DE_TV_MIX", de_rules)

        de_ch_text = "Diese Maßnahme reduziert die Latenz deutlich."
        self.assertIn("T2_DECH_ESZETT", {f["rule_id"] for f in unslop_lint.lint_text(de_ch_text, lang="de-CH")["findings"]})

        fr_text = "# Nouvelle Fonctionnalité Cache Locale\n\nPourquoi? C'est clair et c’est rapide à 12:30!"
        fr_rules = {f["rule_id"] for f in unslop_lint.lint_text(fr_text, lang="fr")["findings"]}
        self.assertIn("T2_TITLE_CASE_HEADING", fr_rules)
        self.assertIn("T2_FR_DOUBLE_PUNCT_SPACE", fr_rules)
        self.assertIn("T2_FR_APOSTROPHE_MIX", fr_rules)

        es_text = "La actualización salió en Enero para corregir el servidor."
        self.assertIn("T2_ES_CAPITALIZATION", {f["rule_id"] for f in unslop_lint.lint_text(es_text, lang="es")["findings"]})

        pt_pt_bad = "Você precisa verificar o arquivo no celular antes de baixar."
        self.assertIn("T2_PT_VARIETY_DRIFT", {f["rule_id"] for f in unslop_lint.lint_text(pt_pt_bad, lang="pt-PT")["findings"]})

        pt_pt_good = "O utilizador verifica o ficheiro no ecrã do telemóvel antes de descarregar."
        self.assertEqual([], unslop_lint.lint_text(pt_pt_good, lang="pt-PT")["findings"])

        ru_text = 'Система—это «модуль» и "кэш" в одном файле.'
        self.assertIn("T2_RU_TYPOGRAPHY", {f["rule_id"] for f in unslop_lint.lint_text(ru_text, lang="ru")["findings"]})

        for loc, sample in (
            ("it", "# Nuova Funzione Del Modulo\n\nIl sistema—veloce—funziona."),
            ("pl", "# Nowa Funkcja Systemu Pamięci\n\nSystem—szybki—działa poprawnie."),
            ("nl", "# Nieuwe Functie Van Cache\n\nHet systeem—snel—werkt goed."),
            ("sv", "# Nytt Stöd För Cache\n\nSystemet—snabbt—fungerar nu."),
        ):
            with self.subTest(loc=loc):
                rules = {f["rule_id"] for f in unslop_lint.lint_text(sample, lang=loc)["findings"]}
                self.assertIn("T2_DASH_STYLE", rules)
                self.assertIn("T2_TITLE_CASE_HEADING", rules)

        he_text = "שינוי ראשון — בדיקה ראשונה — וגם בדיקה שנייה."
        self.assertIn("T2_EM_DASH_DENSITY", {f["rule_id"] for f in unslop_lint.lint_text(he_text, lang="he")["findings"]})

        vi_text = "Thay đổi này—nhanh hơn—và ổn định—hơn—trước."
        self.assertIn("T2_EM_DASH_DENSITY", {f["rule_id"] for f in unslop_lint.lint_text(vi_text, lang="vi")["findings"]})

        zh_cn_bad = "这次优化提升了速度,并且保持了原有接口。"
        self.assertIn("T2_ZH_HALFWIDTH_PUNCT", {f["rule_id"] for f in unslop_lint.lint_text(zh_cn_bad, lang="zh-CN")["findings"]})

    def test_ar_fa_tr_hi_th_id_rules(self) -> None:
        ar_text = "هل يعمل هذا التحديث? حسنا, علاوة على ذلك يسرع الأداء."
        ar_rules = {f["rule_id"] for f in unslop_lint.lint_text(ar_text, lang="ar", medium="reply")["findings"]}
        self.assertIn("T2_AR_LATIN_PUNCT", ar_rules)
        self.assertIn("T2_AR_DIGLOSSIA_REPLY", ar_rules)

        fa_bad = "این ابزار بینالمللی به خوبی بهرهگیری میشود, آیا تست شد?"
        fa_report = unslop_lint.lint_text(fa_bad, lang="fa")
        fa_rules = {f["rule_id"] for f in fa_report["findings"]}
        self.assertIn("T2_FA_ZWNJ_OMISSION", fa_rules)
        self.assertIn("T2_FA_LATIN_PUNCT", fa_rules)
        self.assertFalse(fa_report["ok"])

        fa_good = "این ابزار بین‌المللی به خوبی بهره‌گیری می‌شود، آیا آزمایش شد؟"
        self.assertEqual([], unslop_lint.lint_text(fa_good, lang="fa")["findings"])

        tr_bad = "Unutulmamalıdırki bu ayar her zaman tutarlı çalışır."
        self.assertIn("T2_TR_KI_SPACING", {f["rule_id"] for f in unslop_lint.lint_text(tr_bad, lang="tr")["findings"]})

        hi_bad = "यह बदलाव कैश की गति बढ़ाता है."
        self.assertIn("T2_HI_ASCII_PERIOD", {f["rule_id"] for f in unslop_lint.lint_text(hi_bad, lang="hi")["findings"]})

        th_bad = "แม้จะมีข้อดีหลายประการ แต่ยังต้องเผชิญกับความท้าทายในการปรับใช้งาน"
        self.assertIn("T2_TH_SCHEMATIC_OUTLOOK", {f["rule_id"] for f in unslop_lint.lint_text(th_bad, lang="th")["findings"]})

        id_reply = "Dengan demikian, perbaikan ini dapat dijalankan langsung."
        self.assertIn("T2_ID_BAKU_REPLY", {f["rule_id"] for f in unslop_lint.lint_text(id_reply, lang="id", medium="reply")["findings"]})


class Tier3CoOccurrenceTests(unittest.TestCase):
    def test_single_formal_word_does_not_false_positive(self) -> None:
        cases = [
            ("en", "This single step is crucial before running the integration suite."),
            ("ko", "또한 메모리 상한을 512 MB로 고정했습니다."),
            ("fr", "En somme, le lecteur lit les blocs en une seule passe."),
            ("zh-CN", "综上所述，该方案降低了内存占用。"),
            ("ar", "أكد المهندس أن التحديث يقلل زمن الاستجابة بمقدار الثلث."),
        ]
        for lang, text in cases:
            with self.subTest(lang=lang):
                report = unslop_lint.lint_text(text, lang=lang)
                self.assertEqual([], report["findings"], report)
                self.assertTrue(report["ok"])

    def test_co_occurring_families_trigger_tier3_cluster(self) -> None:
        cases = [
            (
                "en",
                "In this article, we will explore caching. It is not just a speedup, but also a crucial cornerstone that delves into vibrant innovation.",
            ),
            (
                "ko",
                "이번 글에서는 캐시를 살펴보겠습니다. 이는 단순히 속도 개선이 아니라 중추적인 역할을 하며, 전문가들은 핵심적인 전환점이라고 입을 모읍니다.",
            ),
            (
                "fr",
                "Dans cet article, nous explorons le cache. Ce gain ne provient pas seulement du tri, mais il joue un rôle crucial dans ce paysage.",
            ),
            (
                "de",
                "In diesem Artikel sehen wir uns den Cache an. Das System ist nicht nur schnell, sondern auch entscheidend und spielt eine entscheidende Rolle.",
            ),
            (
                "ja",
                "本記事ではキャッシュを紹介します。単なる最適化ではなく、専門家は画期的な一歩だと指摘しています。一方、極めて重要です。",
            ),
            (
                "zh-TW",
                "本文將介紹快取機制。不僅速度提升，而且業界人士指出這是關鍵一步。此外，值得深入探討。",
            ),
            (
                "ar",
                "في هذا المقال سنتناول التحديث الجديد. لا يقتصر الأمر على السرعة بل يلعب دوراً محورياً في عالم اليوم المتسارع.",
            ),
            (
                "fa",
                "در این مقاله به این ابزار می‌پردازیم. نه تنها سریع است بلکه نقش حیاتی ایفا می‌کند و کارشناسان بر این باورند.",
            ),
        ]
        for lang, text in cases:
            with self.subTest(lang=lang):
                report = unslop_lint.lint_text(text, lang=lang)
                self.assertIn("T3_SLOP_CLUSTER", {f["rule_id"] for f in report["findings"]}, report)


class CLISmokeTests(unittest.TestCase):
    def _run(self, args: list[str], *, stdin_text: str | None = None) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-I", "-S", "-B", str(SCRIPT_PATH), *args],
            input=stdin_text,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )

    def test_list_locales_and_compact_json_and_strict_mode(self) -> None:
        res_locales = self._run(["--list-locales"])
        self.assertEqual(0, res_locales.returncode, res_locales.stderr)
        locales = json.loads(res_locales.stdout.strip())
        self.assertEqual(list(unslop_lint.SUPPORTED_LOCALES), locales)
        self.assertEqual(24, len(locales))

        res_warn = self._run(["-", "--lang", "en", "--medium", "docs"], stdin_text="Use “straight” quotes.\n")
        self.assertEqual(0, res_warn.returncode, res_warn.stderr)
        lines = res_warn.stdout.strip().splitlines()
        self.assertEqual(1, len(lines), "JSON output must stay compact single-line")
        payload = json.loads(lines[0])
        self.assertGreater(payload["counts"]["warnings"], 0)

        res_strict = self._run(["-", "--lang", "en", "--medium", "docs", "--strict"], stdin_text="Use “straight” quotes.\n")
        self.assertEqual(1, res_strict.returncode)

        with tempfile.TemporaryDirectory() as tmp:
            sample = Path(tmp) / "pr.md"
            sample.write_text("## Summary\n수정 내용을 정리했습니다.\n", encoding="utf-8")
            res_err = self._run([str(sample), "--medium", "pr", "--format", "text"])
            self.assertEqual(1, res_err.returncode)
            self.assertIn("T1_PR_ENGLISH_HEADING_LEAK", res_err.stdout)

    def test_invalid_arguments_exit_2(self) -> None:
        self.assertEqual(2, self._run(["--lang", "xx-invalid"]).returncode)
        self.assertEqual(2, self._run(["--diff-chars", "-1"]).returncode)


if __name__ == "__main__":
    unittest.main()
