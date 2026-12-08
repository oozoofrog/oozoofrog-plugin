#!/usr/bin/env python3
"""Deterministic multilingual AI-slop and orthotypography linter.

Standard-library only. Supports 23 locales across 24 canonical tags (including
de-CH) using 3 ordered tiers: hard structural/epistemic gates, locale-by-medium
orthotypography checks, and co-occurrence-gated syntactic/LexA cluster checks.
"""
from __future__ import annotations

import argparse
from bisect import bisect_right
from dataclasses import dataclass, field
import json
from pathlib import Path
import re
import sys
from typing import Iterable

SUPPORTED_LOCALES: tuple[str, ...] = (
    "en",
    "ko",
    "ja",
    "zh-CN",
    "zh-TW",
    "de",
    "de-CH",
    "fr",
    "es",
    "pt-BR",
    "pt-PT",
    "it",
    "ru",
    "pl",
    "nl",
    "sv",
    "ar",
    "fa",
    "he",
    "tr",
    "hi",
    "id",
    "vi",
    "th",
)

SUPPORTED_MEDIA: tuple[str, ...] = (
    "general",
    "docs",
    "pr",
    "blog",
    "reply",
    "commit",
)

LOCALE_ALIASES: dict[str, str] = {
    "en": "en",
    "en-us": "en",
    "en-gb": "en",
    "ko": "ko",
    "ko-kr": "ko",
    "ja": "ja",
    "ja-jp": "ja",
    "zh": "zh-CN",
    "zh-cn": "zh-CN",
    "zh-hans": "zh-CN",
    "zh-sg": "zh-CN",
    "zh-tw": "zh-TW",
    "zh-hant": "zh-TW",
    "zh-hk": "zh-TW",
    "de": "de",
    "de-de": "de",
    "de-at": "de",
    "de-ch": "de-CH",
    "fr": "fr",
    "fr-fr": "fr",
    "fr-ca": "fr",
    "es": "es",
    "es-es": "es",
    "es-419": "es",
    "pt": "pt-BR",
    "pt-br": "pt-BR",
    "pt-pt": "pt-PT",
    "it": "it",
    "it-it": "it",
    "ru": "ru",
    "ru-ru": "ru",
    "pl": "pl",
    "pl-pl": "pl",
    "nl": "nl",
    "nl-nl": "nl",
    "sv": "sv",
    "sv-se": "sv",
    "ar": "ar",
    "ar-sa": "ar",
    "ar-eg": "ar",
    "fa": "fa",
    "fa-ir": "fa",
    "he": "he",
    "he-il": "he",
    "iw": "he",
    "tr": "tr",
    "tr-tr": "tr",
    "hi": "hi",
    "hi-in": "hi",
    "id": "id",
    "id-id": "id",
    "vi": "vi",
    "vi-vn": "vi",
    "th": "th",
    "th-th": "th",
}

MASK_CHAR = "\uE000"

EMOJI_RANGE = (
    "["
    "\U0001F300-\U0001F5FF"
    "\U0001F600-\U0001F64F"
    "\U0001F680-\U0001F6FF"
    "\U0001F900-\U0001F9FF"
    "\U0001FA70-\U0001FAFF"
    "\u2600-\u26FF"
    "\u2700-\u27BF"
    "]"
)

# Strictly disjoint Simplified vs Traditional Chinese character discriminators.
SIMP_UNIQUE_CHARS = frozenset(
    "这说对开关时后与从们经发现过学写读语请让将给还进里样问设实构优运环档检视验证测论资软网务络据库馈质吗单览统团队浏"
    "为个国会来点车东长门体"
)
TRAD_UNIQUE_CHARS = frozenset(
    "這說對開關時後與從們經發現過學寫讀語請讓將給還進裡樣問設實構優運環檔檢視驗證測論資軟網務絡據庫饋質嗎單覽統團隊瀏"
    "為個國會來點車東長門體內"
)

PERSIAN_UNIQUE_CHARS = frozenset("پچژگک")
PERSIAN_ALEF_YEH = frozenset("\u06CC")  # Persian yeh
ARABIC_UNIQUE_CHARS = frozenset("\u0629\u0643\u0649\u0623\u0625\u0624\u0626")

PERSIAN_STOPWORDS = frozenset({
    "است", "نیست", "که", "برای", "این", "آن", "با", "از", "در", "به", "را",
    "شود", "کند", "کنند", "کرد", "باشد", "های", "می", "نمی",
})
ARABIC_STOPWORDS = frozenset({
    "في", "من", "على", "إلى", "الى", "عن", "أن", "ان", "هذا", "هذه",
    "التي", "الذي", "مع", "قد", "كان", "لا", "ما", "كل", "أو", "ثم", "كما", "حيث",
})

LATIN_STOPWORDS: dict[str, dict[str, float]] = {
    "en": {
        "the": 2.5, "and": 2.0, "is": 2.0, "are": 2.0, "to": 1.6, "of": 1.8,
        "that": 2.0, "this": 2.0, "with": 2.0, "for": 1.8, "from": 2.0,
        "which": 2.2, "should": 2.2, "have": 2.0, "has": 2.0, "was": 2.0,
    },
    "de": {
        "und": 2.5, "der": 2.2, "die": 2.0, "das": 2.5, "ist": 2.5, "nicht": 2.8,
        "mit": 2.2, "für": 2.8, "auf": 2.2, "den": 2.0, "dem": 2.5, "eine": 2.5,
        "einen": 2.5, "wir": 2.2, "sie": 2.0, "auch": 2.5, "über": 2.5, "wird": 2.5,
    },
    "fr": {
        "le": 2.2, "la": 1.8, "les": 2.2, "des": 2.4, "une": 2.2, "est": 2.0,
        "dans": 2.6, "pour": 2.4, "pas": 2.4, "qui": 2.0, "avec": 2.5, "nous": 2.5,
        "vous": 2.5, "cette": 2.6, "être": 2.6, "mais": 2.4, "plus": 1.8,
    },
    "es": {
        "el": 2.0, "los": 2.4, "las": 2.4, "del": 2.2, "que": 1.8, "para": 2.0,
        "por": 2.0, "con": 2.2, "como": 2.0, "pero": 2.4, "más": 2.5, "una": 2.0,
        "esta": 2.2, "este": 2.2, "sobre": 2.2, "también": 2.8, "entre": 2.0,
    },
    "pt-BR": {
        "os": 2.2, "as": 1.8, "dos": 2.5, "das": 2.5, "não": 3.0, "uma": 2.0,
        "para": 1.8, "com": 2.0, "mais": 2.2, "como": 1.8, "são": 2.8, "está": 2.4,
        "isso": 2.5, "você": 3.5, "pelo": 2.4, "pela": 2.4, "também": 2.6,
    },
    "it": {
        "il": 2.4, "lo": 2.0, "gli": 3.0, "che": 2.0, "della": 2.8, "delle": 2.8,
        "degli": 3.0, "nel": 2.6, "nella": 2.8, "non": 2.0, "per": 2.0, "con": 2.0,
        "sono": 2.6, "più": 2.8, "questo": 2.6, "questa": 2.6, "anche": 2.6,
    },
    "pl": {
        "jest": 3.0, "się": 3.2, "nie": 2.4, "że": 3.2, "oraz": 3.0, "dla": 2.6,
        "przez": 3.0, "jako": 2.8, "można": 3.0, "które": 3.2, "tylko": 2.8,
    },
    "nl": {
        "het": 2.6, "een": 2.6, "van": 2.6, "dat": 2.4, "voor": 2.6, "met": 2.4,
        "niet": 2.8, "zijn": 2.8, "aan": 2.4, "maar": 2.6, "wordt": 2.8, "ook": 2.6,
        "deze": 2.6, "omdat": 2.8,
    },
    "sv": {
        "och": 3.0, "att": 2.8, "det": 2.6, "som": 2.6, "ett": 2.8, "är": 3.0,
        "på": 2.8, "för": 2.8, "med": 2.6, "till": 2.6, "inte": 3.0, "kan": 2.0,
        "också": 3.0,
    },
    "tr": {
        "bir": 2.8, "bu": 2.6, "ve": 2.0, "için": 3.2, "ile": 2.6, "olarak": 3.2,
        "daha": 2.6, "çok": 2.8, "ancak": 3.0, "gibi": 2.8, "üzerinde": 3.0,
    },
    "vi": {
        "của": 3.2, "và": 3.0, "là": 2.8, "trong": 2.8, "cho": 2.6, "không": 3.2,
        "những": 3.2, "được": 3.2, "này": 3.0, "một": 3.0, "các": 3.0,
    },
    "id": {
        "yang": 3.2, "dan": 2.8, "di": 2.2, "untuk": 3.0, "dengan": 3.0, "ini": 2.6,
        "itu": 2.6, "tidak": 3.0, "adalah": 3.0, "pada": 2.6, "dalam": 2.8,
        "dapat": 2.8, "juga": 2.6, "secara": 2.8,
    },
}

PT_PT_MARKERS = re.compile(
    r"\b(?:ecrã|telemóvel|ficheiro|ficheiros|utilizador|utilizadores|autocarro|"
    r"aplicação|aplicações|descarregar|estou a|está a|estão a|a fazer|facto|óptimo)\b",
    re.IGNORECASE,
)
PT_BR_MARKERS = re.compile(
    r"\b(?:você|vocês|tela|celular|arquivo|arquivos|usuário|usuários|ônibus|"
    r"aplicativo|aplicativos|baixar|estou \w+ndo|está \w+ndo|estão \w+ndo)\b",
    re.IGNORECASE,
)

# Tier 1 language-agnostic and multilingual residue patterns.
CHATBOT_RESIDUE_PATTERNS: tuple[tuple[str, str], ...] = (
    ("en", r"(?i)\b(?:i hope this helps|hope this helps|let me know if you need|feel free to ask|happy to help|if you have any questions)\b[!.]?"),
    ("en", r"(?i)\bas an ai(?: language model)?\b"),
    ("ko", r"(?:도움이\s*되셨기를\s*바랍니다|도움이\s*되었길\s*바랍니다|궁금한\s*점이\s*있으시면\s*언제든|추가로\s*필요한\s*사항이\s*있으시면)[!.]?"),
    ("ja", r"(?:承知いたしました|お役に立てれば幸いです|何かご不明な点がございましたら)"),
    ("zh-CN", r"(?:希望对您有所帮助|如果还有任何问题|请随时告诉我|作为人工智能)"),
    ("zh-TW", r"(?:希望對您有所幫助|如果還有任何問題|請隨時告訴我|作為人工智慧)"),
    ("de", r"(?i)(?:ich hoffe,\s*das hilft|lassen Sie mich wissen,\s*wenn Sie|falls Sie weitere Fragen haben|als KI-Sprachmodell)"),
    ("fr", r"(?i)(?:j['’]espère que cela vous aidera|n['’]hésitez pas à me demander|n['’]hésitez pas si vous avez d['’]autres questions|en tant qu['’]ia)"),
    ("es", r"(?i)(?:espero que esto te ayude|no dudes en preguntar|si tienes más preguntas|como modelo de lenguaje)"),
    ("pt", r"(?i)(?:espero que isso ajude|espero que isto ajude|se precisar de mais alguma coisa|como uma ia)"),
    ("it", r"(?i)(?:spero che questo ti aiuti|non esitare a chiedere|se hai altre domande|come modello di linguaggio)"),
    ("ru", r"(?i)(?:я надеюсь,\s*это помогло вам|не стесняйтесь спрашивать|если у вас есть вопросы|как языковая модель)"),
    ("pl", r"(?i)(?:mam nadzieję,\s*że to pomoże|daj znać,\s*jeśli potrzebujesz|jako model językowy)"),
    ("nl", r"(?i)(?:ik hoop dat dit helpt|laat het me weten als je|als taalmodel)"),
    ("sv", r"(?i)(?:jag hoppas att detta hjälper|hör av dig om du behöver|som språkmodell)"),
    ("ar", r"(?:آمل أن يكون هذا مفيد[اًا]|أتمنى أن يساعدك هذا|لا تتردد في السؤال)"),
    ("fa", r"(?:امیدوارم این پاسخ مفید بوده باشد|اگر سوال دیگری دارید بپرسید)"),
    ("he", r"(?:מקווה שזה עוזר|אשמח לעזור בהמשך|כמודל שפה)"),
    ("tr", r"(?i)(?:umarım bu yardımcı olur|başka sorunuz varsa çekinmeyin|bir yapay zeka olarak)"),
    ("hi", r"(?:उम्मीद है यह मददगार होगा|यदि आपका कोई और सवाल है)"),
    ("id", r"(?i)(?:semoga membantu|semoga ini membantu|jangan ragu untuk bertanya)"),
    ("vi", r"(?i)(?:hy vọng điều này hữu ích|nếu bạn có thêm câu hỏi|đừng ngần ngại hỏi)"),
    ("th", r"(?:หวังว่าข้อมูลนี้จะเป็นประโยชน์|หากมีคำถามเพิ่มเติมสามารถถามได้เลย)"),
)

SYCOPHANCY_OPENER_RE = re.compile(
    r"^(?:"
    r"great question|excellent question|you['’]re absolutely right|that['’]s a great point|"
    r"certainly!|absolutely!|"
    r"좋은\s*지적입니다|좋은\s*질문입니다|정확히\s*짚으셨습니다|맞습니다[!.]|"
    r"素晴らしい質問ですね|おっしゃる通りです|"
    r"这是一个很好的问题|這是一個很好的問題|您说得完全正确|您說得完全正確|"
    r"hervorragende Frage|du hast völlig recht|sie haben völlig recht|"
    r"excellente question|vous avez tout à fait raison|tu as tout à fait raison|"
    r"¡?excelente pregunta|tienes toda la razón|"
    r"ótima pergunta|excelente pergunta|você tem toda razão|"
    r"ottima domanda|hai perfettamente ragione|"
    r"отличный вопрос|вы абсолютно правы|"
    r"świetne pytanie|masz absolutną rację|"
    r"uitstekende vraag|je hebt helemaal gelijk|"
    r"bra fråga|du har helt rätt|"
    r"سؤال رائع|أنت محق تمام[اًا]|"
    r"سوال بسیار خوبی است|کاملاً حق با شماست|"
    r"שאלה מצוינת|אתה צודק לחלוטין|"
    r"harika bir soru|kesinlikle haklısınız|elbette!|"
    r"बहुत अच्छा सवाल है|आप बिल्कुल सही कह रहे हैं|"
    r"pertanyaan yang bagus|anda benar sekali|"
    r"câu hỏi tuyệt vời|bạn hoàn toàn đúng|"
    r"คำถามที่ดีมาก"
    r")[!！.,:：\s]*",
    re.IGNORECASE,
)

EMOJI_BULLET_OR_HEADING_RE = re.compile(
    rf"(?m)^[ \t]*(?:[-*+]\s+|#{{1,6}}\s+){EMOJI_RANGE}+"
)
BOLD_COLON_BULLET_RE = re.compile(r"(?m)^[ \t]*[-*+]\s+\*\*[^*\n]{2,60}[:：]\*\*")
AGENT_TRAILER_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"(?im)^[ \t]*Co-Authored-By:\s*.*?(?:Claude|Anthropic|Codex|Copilot|Cursor|Gemini|Devin|OpenAI).*$"),
    re.compile(r"(?i)(?:<!--\s*)?(?:🤖\s*)?Generated with \[?Claude Code"),
    re.compile(r"(?im)^[ \t]*#{1,6}\s+Summary by (?:CodeRabbit|Sourcery)\b.*$"),
)
PR_ENGLISH_HEADING_RE = re.compile(
    r"(?im)^[ \t]{0,3}#{1,4}[ \t]+(?:Summary|TL;DR|Overview|Test[ \t]+Plan|Tests?|Testing|"
    r"Changes|What[ \t]+Changed|Why|Verification|Background|Motivation|Files[ \t]+Changed|"
    r"Blast[ \t]+Radius|Trade-?offs?)[ \t]*$"
)

META_PREAMBLE_WRAPPER_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(
        r"(?i)\b(?:here is (?:the |a )?(?:revised|updated|rewritten|polished|cleaned(?:-up)?|final) "
        r"(?:version|draft|article|post|copy|text|email|message)|"
        r"below is (?:the |a )?(?:revised|updated|rewritten|polished|final) "
        r"(?:version|draft|article|post|text)|"
        r"i have (?:revised|rewritten|edited|updated|polished) (?:the |this )?"
        r"(?:text|draft|article|post|document)|"
        r"(?:as requested|per your (?:request|instructions)),\s*(?:here is|below is|i have))\b"
    ),
    re.compile(
        r"(?:(?:요청하신|말씀하신|지시하신)\s*(?:대로|내용을\s*바탕으로|톤에\s*맞춰|방향에\s*맞춰)?\s*"
        r"(?:초안|수정본|글|문서|답장|버전)?(?:을|를)?\s*(?:작성|정리|다듬|수정|준비)"
        r"(?:했습니다|해\s*드렸습니다|해\s*보았습니다)|"
        r"(?:아래는|다음은)\s*(?:요청하신|수정된|다듬은|완성된)\s*(?:글|초안|문서|수정본|버전|답장)(?:입니다|이에요)|"
        r"(?:AI\s*슬롭|번역투|군더더기)(?:을|를)\s*(?:제거|정리)(?:하고|해)\s*"
        r"(?:자연스럽게|깔끔하게)?\s*(?:다듬|수정)(?:었습니다|했습니다))"
    ),
    re.compile(
        r"(?:(?:ご要望|ご指示)(?:に沿って|に合わせて|に基づき)(?:作成|修正|執筆|編集)しました|"
        r"(?:以下は|こちらが)(?:修正後|改訂版|ご要望の)(?:文章|記事|ドラフト|原稿)です|"
        r"(?:以下是|下面是)(?:为您|為您|根据您的要求|根據您的要求|修改后|修改後|整理后|整理後|润色后|潤飾後){1,2}的?"
        r"(?:版本|草稿|文章|正文|内容|內容)|"
        r"(?:已按|已根据|已根據)(?:您的)?要求(?:修改|调整|調整|去除AI|润色|潤飾))"
    ),
    re.compile(
        r"(?i)(?:hier ist (?:die |der )?(?:überarbeitete|aktualisierte|angepasste|gewünschte) "
        r"(?:fassung|version|entwurf|text|artikel)|"
        r"ich habe den text (?:wie gewünscht|entsprechend) (?:überarbeitet|angepasst)|"
        r"voici la (?:version|rédaction) (?:révisée|corrigée|mise à jour|demandée)|"
        r"ci-dessous le (?:brouillon|texte|article) demandé|"
        r"j['’]ai (?:révisé|adapté|corrigé) le texte (?:selon vos consignes|comme demandé)|"
        r"aquí tienes la versión revisada|aqui está a versão revisada|ecco la versione rivista|"
        r"вот переработанная версия|oto poprawiona wersja|hier is de herziene versie|"
        r"här är den reviderade versionen|إليك النسخة المنقحة|در ادامه نسخه ویرایش‌شده|"
        r"הנה הגרסה הערוכה|işte düzenlenmiş sürüm|यहाँ संशोधित संस्करण है|"
        r"berikut versi yang telah diperbaiki|dưới đây là phiên bản đã chỉnh sửa|"
        r"นี่คือฉบับที่ปรับแก้แล้ว)"
    ),
    re.compile(
        r"(?im)^[ \t]{0,3}(?:#{1,4}[ \t]+|\*\*)(?:Key changes made|What I changed|"
        r"Summary of changes made|Notes on (?:this draft|edits|tone)|"
        r"수정\s*내역|편집\s*노트|편집\s*메모|작성\s*의도|적용한\s*원칙|톤\s*안내|"
        r"主な変更点|編集メモ|執筆ノート|修改说明|修改說明|编辑说明|編輯說明|写作说明|寫作說明|"
        r"Wichtigste Änderungen|Hinweise zur Bearbeitung|Modifications apportées|Notes de rédaction)"
        r"(?:\*\*)?[ \t]*[:：]?[ \t]*$"
    ),
)

SELF_EXPLANATORY_META_BLOCK_RE = re.compile(
    r"(?im)(?:^[ \t>*-]*|[·|•][ \t]*)(?:\*\*)?"
    r"(?:Estimated[ \t]+reading[ \t]+time|Reading[ \t]+time|Read[ \t]+time|"
    r"Target[ \t]+audience|Intended[ \t]+audience|Difficulty[ \t]+level|"
    r"Word[ \t]+count|Character[ \t]+count|Meta[ \t]+description|SEO[ \t]+keywords?|"
    r"Suggested[ \t]+title|Author['’]s?[ \t]+note|Editor['’]s?[ \t]+note|AI[ \t]+note|"
    r"Tone[ \t]*/[ \t]*style[ \t]+notes?|"
    r"예상\s*읽기\s*시간|읽는\s*시간|대상\s*독자|추천\s*독자|독자\s*대상|글자\s*수|"
    r"메타\s*설명|SEO\s*키워드|추천\s*제목|작성\s*방법|조사\s*방법|작성자\s*노트|편집자\s*노트|문서\s*성격|"
    r"想定読了時間|読了時間|対象読者|想定読者|メタディスクリプション|SEOキーワード|タイトル案|執筆メモ|"
    r"预计阅读时间|預計閱讀時間|阅读时间|閱讀時間|目标读者|目標讀者|适用读者|適用讀者|"
    r"元描述|SEO关键词|SEO關鍵字|推荐标题|推薦標題|写作方法|寫作方法|"
    r"Lesezeit|Zielgruppe|Temps de lecture|Public cible|Tiempo de lectura|Público objetivo|"
    r"Tempo de leitura|Público-alvo|Время чтения|Целевая аудитория)"
    r"(?:\*\*)?[ \t]*[:：]"
)

META_FRAMING_LABEL_RE = re.compile(
    r"(?im)^[ \t>*-]*(?:#{1,4}[ \t]+)?(?:\*\*)?"
    r"(?:TL;DR|Key[ \t]+Takeaways?|What[ \t]+You(?:'ll|[ \t]+Will)[ \t]+Learn|"
    r"The[ \t]+Bottom[ \t]+Line|Why[ \t]+This[ \t]+Matters|"
    r"The[ \t]+One[ \t]+Thing[ \t]+to[ \t]+Remember|The[ \t]+Key[ \t]+Insight|"
    r"핵심\s*요약|세\s*줄\s*요약|한\s*줄\s*요약|"
    r"이\s*글에서\s*(?:다루는|알\s*수\s*있는)\s*내용|이\s*글을\s*읽으면|기억해야\s*할\s*핵심|"
    r"この記事でわかること|この記事のポイント|要点まとめ|結論ファースト|"
    r"核心要点|核心要點|本文要点|本文要點|一句话总结|一句話總結|你将学到|你將學到|"
    r"Das[ \t]+Wichtigste[ \t]+in[ \t]+Kürze|Ce[ \t]+qu['’]il[ \t]+faut[ \t]+retenir|"
    r"Lo[ \t]+que[ \t]+aprenderás|Puntos[ \t]+clave|O[ \t]+que[ \t]+você[ \t]+vai[ \t]+aprender|"
    r"Pontos-chave|Главное[ \t]+кратко)"
    r"(?:\*\*)?[ \t]*[:：]?[ \t]*$"
)

META_PACING_THEATER_RE = re.compile(
    r"(?i)(?:\b(?:here is the part worth slowing down on|here is where it gets interesting|"
    r"the thing to walk away with|let['’]s break this down|here['’]s the breakdown)\b|"
    r"지금부터\s*차근차근\s*(?:살펴|알아)보겠습니다|하나씩\s*풀어보겠습니다|"
    r"다음\s*섹션에서는|위에서\s*살펴본\s*것처럼|"
    r"順番に解説していきます|詳しく見ていきましょう|次のセクションでは|"
    r"接下来让我们看看|接下來讓我們看看|下面我们逐一来看|下面我們逐一來看)"
)

META_PLACEHOLDER_RE = re.compile(
    r"(?i)(?:\[(?:Insert|Add|Include)\s+[^\]\n]{2,50}\s+here\]|"
    r"\[(?:TODO|TBD|FIXME)(?:\s*[:：][^\]\n]{0,80})?\]|"
    r"\[(?:여기에\s*[^\]\n]{1,30}\s*(?:삽입|추가)|(?:이미지|스크린샷|링크|표)\s*(?:삽입|추가))\]|"
    r"\[ここに[^\]\n]{1,30}(?:挿入|追加)\]|"
    r"\[在此(?:插入|加入)[^\]\n]{1,30}\]|"
    r"\((?:approx\.?|~)?\s*\d+\s*words?\)|"
    r"\(약\s*\d+\s*분\s*소요\))"
)

# Tier 2 definitions
CURLY_QUOTES_RE = re.compile(r"[“”‘’]")

ZHTW_MAINLAND_TERMS: dict[str, tuple[str, str]] = {
    "視頻": ("error", "影片"),
    "軟件": ("error", "軟體"),
    "網絡": ("error", "網路"),
    "數據庫": ("error", "資料庫"),
    "服務器": ("error", "伺服器"),
    "內存": ("error", "記憶體"),
    "默認": ("error", "預設"),
    "反饋": ("error", "回饋"),
    "打印": ("error", "列印"),
    "質量": ("warning", "品質"),
    "信息": ("warning", "資訊"),
    "代碼": ("warning", "程式碼"),
    "列表": ("warning", "清單"),
    "接口": ("warning", "介面"),
}

PT_PT_TO_BR: dict[str, str] = {
    "ecrã": "tela",
    "telemóvel": "celular",
    "ficheiro": "arquivo",
    "ficheiros": "arquivos",
    "utilizador": "usuário",
    "utilizadores": "usuários",
    "autocarro": "ônibus",
    "aplicação": "aplicativo",
    "descarregar": "baixar",
}

PT_BR_TO_PT: dict[str, str] = {
    "você": "o senhor/tu or omitted subject",
    "vocês": "os senhores/vós",
    "tela": "ecrã",
    "celular": "telemóvel",
    "arquivo": "ficheiro",
    "arquivos": "ficheiros",
    "usuário": "utilizador",
    "usuários": "utilizadores",
    "ônibus": "autocarro",
    "aplicativo": "aplicação",
    "aplicativos": "aplicações",
    "baixar": "transferir/descarregar",
}

FA_ZWNJ_MAP: dict[str, str] = {
    "بینالمللی": "بین‌المللی",
    "بهرهگیری": "بهره‌گیری",
    "سرمایهگذاری": "سرمایه‌گذاری",
    "برنامهریزی": "برنامه‌ریزی",
    "جمعآوری": "جمع‌آوری",
    "راهاندازی": "راه‌اندازی",
    "پیشبینی": "پیش‌بینی",
    "میشود": "می‌شود",
    "میکند": "می‌کند",
    "میکنند": "می‌کنند",
    "میتواند": "می‌تواند",
    "میباشد": "می‌باشد",
    "میگوید": "می‌گوید",
    "نمیشود": "نمی‌شود",
    "نمیکند": "نمی‌کند",
    "نمیتواند": "نمی‌تواند",
}

TR_FUSED_KI_MAP: dict[str, str] = {
    "unutulmamalıdırki": "unutulmamalıdır ki",
    "şüphesizki": "şüphesiz ki",
    "demekki": "demek ki",
    "görülmektedirki": "görülmektedir ki",
    "bilinmektedirki": "bilinmektedir ki",
    "anlaşılmaktadırki": "anlaşılmaktadır ki",
}

LATIN_SMALL_FUNC_WORDS = frozenset({
    "de", "du", "des", "la", "le", "les", "et", "en", "à", "au", "aux", "pour",
    "par", "sur", "un", "une", "avec", "dans", "el", "los", "las", "del", "y",
    "o", "a", "os", "as", "di", "il", "lo", "gli", "per", "con", "da", "e",
    "het", "van", "een", "met", "voor", "och", "att", "i", "på", "för", "med",
    "w", "z", "do", "na", "dla",
})


@dataclass(frozen=True)
class Tier3Spec:
    negative_contrast: tuple[str, ...]
    meta_preview_or_closer: tuple[str, ...]
    calque_or_vague_attr: tuple[str, ...]
    lexa_terms: tuple[str, ...]


TIER3_SPECS: dict[str, Tier3Spec] = {
    "en": Tier3Spec(
        negative_contrast=(
            r"(?i)\bnot (?:just|only|merely)\b[^.!?\n]{1,120}\bbut (?:also\b)?",
            r"(?i)\brather than\b[^.!?\n]{1,80},\s*it\s+(?:actually|truly|fundamentally)\b",
        ),
        meta_preview_or_closer=(
            r"(?i)\bin this (?:article|post|guide|section),\s+we(?:'ll| will)\s+(?:explore|dive|walk|look)\b",
            r"(?i)\b(?:in conclusion|all in all|at the end of the day|the future looks bright)\b",
        ),
        calque_or_vague_attr=(
            r"(?i)\b(?:experts|researchers|observers|critics) (?:believe|argue|note|agree)\b",
            r"(?i)\b(?:rich tapestry|testament to|double-edged sword|beacon of|paradigm shift|serves as a)\b",
        ),
        lexa_terms=(
            r"(?i)\bdelve(?:s|d|ing)?\b", r"(?i)\bunderscore(?:s|d|ing)?\b", r"(?i)\bcrucial\b",
            r"(?i)\bpivotal\b", r"(?i)\badditionally\b", r"(?i)\bemphasize(?:s|d|ing)?\b",
            r"(?i)\bshowcase(?:s|d|ing)?\b", r"(?i)\bintricate\b", r"(?i)\bvibrant\b",
            r"(?i)\brevolutionize(?:s|d|ing)?\b", r"(?i)\bleverage(?:s|d|ing)?\b", r"(?i)\bseamless(?:ly)?\b",
        ),
    ),
    "ko": Tier3Spec(
        negative_contrast=(
            r"(?:단순히|단지)\s*[^.!?\n]{1,90}(?:아니라|아닌)",
            r"[^.!?\n]{1,40}뿐만\s*아니라",
        ),
        meta_preview_or_closer=(
            r"(?:이번\s*글에서는|이\s*글에서는|본고에서는|먼저\s*[^.!?\n]{1,40}(?:살펴보겠습니다|알아보겠습니다))",
            r"(?:결론적으로\s*말씀드리자면|요약하자면\s*결국|앞으로의\s*행보가\s*기대됩니다)",
        ),
        calque_or_vague_attr=(
            r"(?:전문가들은|업계\s*관계자들은|일각에서는)\s*[^.!?\n]{1,40}(?:강조합니다|입을\s*모읍니다|평가합니다)",
            r"(?:발목을\s*잡았|게임\s*체인저|패러다임(?:의)?\s*전환|중추적인\s*역할|되어집니다|되어지고)",
        ),
        lexa_terms=(
            r"한편[,\s]", r"또한[,\s]", r"(?:^|\s)그는\s", r"(?:^|\s)그들은\s",
            r"~?에\s*있어서", r"~?를\s*통해", r"핵심적인", r"획기적인", r"다면적인",
        ),
    ),
    "ja": Tier3Spec(
        negative_contrast=(
            r"(?:単なる|ただの|単に)[^。！？\n]{1,60}(?:ではなく|だけでなく)",
            r"[^。！？\n]{1,40}だけでなく[、,\s]*[^。！？\n]{1,40}(?:もまた|さらに)",
        ),
        meta_preview_or_closer=(
            r"(?:本記事では|本稿では|この記事では)[^。！？\n]{1,50}(?:紹介します|解説します|見ていきましょう)",
            r"(?:いかがでしたでしょうか|結論として|まとめると|今後の展開が期待されます)",
        ),
        calque_or_vague_attr=(
            r"(?:専門家は|多くの専門家が|関係者は)[^。！？\n]{1,40}(?:指摘しています|述べています)",
            r"(?:と言えるでしょう|と考えられます|重要な役割を果たしています|豊かなタペストリー|第一に[、・].*?第二に[、・].*?最後に)",
        ),
        lexa_terms=(
            r"然し", r"一方[、,]", r"例えば[、,]", r"特に[、,]", r"喧騒",
            r"において", r"画期的な", r"極めて重要",
        ),
    ),
    "zh-CN": Tier3Spec(
        negative_contrast=(
            r"不仅[^。！？\n]{1,70}(?:而且|还|也)",
            r"不是简单的?[^。！？\n]{1,60}而是",
        ),
        meta_preview_or_closer=(
            r"(?:本文将|在这篇文章中|我们首先来看)",
            r"(?:总而言之|综上所述|展望未来|在保留原意的同时优化)",
        ),
        calque_or_vague_attr=(
            r"(?:专家认为|业内人士指出|值得注意的是)",
            r"(?:发挥着?(?:关键|重要|核心)作用|双刃剑|新的篇章|第一[、，].*?第二[、，].*?第三)",
        ),
        lexa_terms=(
            r"此外", r"赋能", r"抓手", r"闭环", r"加快", r"推动", r"提升", r"多变", r"痛点",
        ),
    ),
    "zh-TW": Tier3Spec(
        negative_contrast=(
            r"不僅[^。！？\n]{1,70}(?:而且|還|也)",
            r"不是單純的?[^。！？\n]{1,60}而是",
        ),
        meta_preview_or_closer=(
            r"(?:本文將|在這篇文章中|我們首先來看)",
            r"(?:總而言之|綜上所述|展望未來|確保內容符合|在保留原意的同時)",
        ),
        calque_or_vague_attr=(
            r"(?:專家認為|業界人士指出|值得注意的是)",
            r"(?:發揮著?(?:關鍵|重要|核心)作用|雙面刃|新的篇章|第一[、，].*?第二[、，].*?第三)",
        ),
        lexa_terms=(
            r"此外", r"賦能", r"值得注意的是", r"至關重要", r"加快", r"推動", r"提升", r"深入探討",
        ),
    ),
    "de": Tier3Spec(
        negative_contrast=(
            r"(?i)\bnicht nur\b[^.!?\n]{1,100}\bsondern auch\b",
        ),
        meta_preview_or_closer=(
            r"(?i)\bin diesem (?:artikel|beitrag|leitfaden)\b[^.!?\n]{1,80}\b(?:sehen wir uns|erfahren sie|schauen wir)\b",
            r"(?i)\b(?:zusammenfassend lässt sich sagen|abschließend bleibt|insgesamt zeigt sich)\b",
        ),
        calque_or_vague_attr=(
            r"(?i)\b(?:experten (?:betonen|sind sich einig|glauben)|reicher kultureller teppich|spielt eine entscheidende rolle)\b",
        ),
        lexa_terms=(
            r"(?i)\beintauchen\b", r"(?i)\bbetonen\b", r"(?i)\bhervorheben\b",
            r"(?i)\bdarüber hinaus\b", r"(?i)\bvielschichtig\b", r"(?i)\btiefgründig\b",
            r"(?i)\bentscheidend\b", r"(?i)\bbahnbrechend\b",
        ),
    ),
    "fr": Tier3Spec(
        negative_contrast=(
            r"(?i)\bne\s+\w+(?:\s+\w+){0,4}\s+pas\b[^.!?\n]{1,100},\s*mais\b",
            r"(?i)\bnon seulement\b[^.!?\n]{1,100}\bmais aussi\b",
        ),
        meta_preview_or_closer=(
            r"(?i)\bdans cet article,\s*nous\s+(?:revenons|allons|explorons|découvrons)\b",
            r"(?i)\b(?:en somme|en conclusion|en fin de compte|il convient de noter)\b",
        ),
        calque_or_vague_attr=(
            r"(?i)\b(?:les experts (?:estiment|s['’]accordent|soulignent)|joue un rôle crucial|faire du sens|riche tapisserie)\b",
        ),
        lexa_terms=(
            r"(?i)\bplonger dans\b", r"(?i)\bcrucial(?:e|es|x)?\b", r"(?i)\bcaptiver\b",
            r"(?i)\bpaysage\b", r"(?i)\brenforcer\b", r"(?i)\bhabilement\b", r"(?i)\btapisserie\b",
        ),
    ),
    "es": Tier3Spec(
        negative_contrast=(
            r"(?i)\bno solo\b[^.!?\n]{1,100}\bsino también\b",
        ),
        meta_preview_or_closer=(
            r"(?i)\ben este artículo\b[^.!?\n]{1,80}\b(?:exploraremos|veremos|analizaremos)\b",
            r"(?i)\b(?:en resumen|en conclusión|al final del día)\b",
        ),
        calque_or_vague_attr=(
            r"(?i)\b(?:cabe destacar que|en el panorama actual|los expertos (?:creen|señalan)|un tapiz de|papel fundamental)\b",
        ),
        lexa_terms=(
            r"(?i)\bsumergirse\b", r"(?i)\bademás\b", r"(?i)\bcrucial\b",
            r"(?i)\bimborrable\b", r"(?i)\bdestacar\b", r"(?i)\bfundamental\b",
        ),
    ),
    "pt-BR": Tier3Spec(
        negative_contrast=(
            r"(?i)\bnão apenas\b[^.!?\n]{1,100}\bmas também\b",
        ),
        meta_preview_or_closer=(
            r"(?i)\bneste artigo\b[^.!?\n]{1,80}\b(?:vamos explorar|veremos|analisaremos)\b",
            r"(?i)\b(?:em resumo|em conclusão|no fim das contas)\b",
        ),
        calque_or_vague_attr=(
            r"(?i)\b(?:vale ressaltar que|no atual cenário|papel fundamental|especialistas (?:apontam|destacam))\b",
        ),
        lexa_terms=(
            r"(?i)\bmergulhar\b", r"(?i)\bdestacar\b", r"(?i)\balém disso\b",
            r"(?i)\bcrucial\b", r"(?i)\bfundamental\b", r"(?i)\bdesempenha\b",
        ),
    ),
    "pt-PT": Tier3Spec(
        negative_contrast=(
            r"(?i)\bnão apenas\b[^.!?\n]{1,100}\bmas também\b",
        ),
        meta_preview_or_closer=(
            r"(?i)\bneste artigo\b[^.!?\n]{1,80}\b(?:vamos explorar|veremos|analisaremos)\b",
            r"(?i)\b(?:em resumo|em conclusão|no fim de contas)\b",
        ),
        calque_or_vague_attr=(
            r"(?i)\b(?:vale a pena notar que|no cenário atual|papel fundamental|especialistas (?:apontam|destacam))\b",
        ),
        lexa_terms=(
            r"(?i)\bmergulhar\b", r"(?i)\bdestacar\b", r"(?i)\balém disso\b",
            r"(?i)\bcrucial\b", r"(?i)\bfundamental\b", r"(?i)\bdesempenha\b",
        ),
    ),
    "it": Tier3Spec(
        negative_contrast=(
            r"(?i)\bnon solo\b[^.!?\n]{1,100}\bma anche\b",
        ),
        meta_preview_or_closer=(
            r"(?i)\bin questo articolo\b[^.!?\n]{1,80}\b(?:esploreremo|vedremo|analizzeremo)\b",
            r"(?i)\b(?:in sintesi|in conclusione)\b",
        ),
        calque_or_vague_attr=(
            r"(?i)\b(?:nel panorama attuale|un ricco arazzo di|gioca un ruolo fondamentale|gli esperti ritengono)\b",
        ),
        lexa_terms=(
            r"(?i)\bimmergersi\b", r"(?i)\binoltre\b", r"(?i)\btuttavia\b",
            r"(?i)\bcruciale\b", r"(?i)\bpalpabile\b", r"(?i)\barazzo\b",
        ),
    ),
    "ru": Tier3Spec(
        negative_contrast=(
            r"(?i)\bне только\b[^.!?\n]{1,100}\bно и\b",
        ),
        meta_preview_or_closer=(
            r"(?i)\bв этой статье мы\b[^.!?\n]{1,80}\b(?:рассмотрим|разберём|узнаем)\b",
            r"(?i)\b(?:в заключение|подводя итоги|резюмируя)\b",
        ),
        calque_or_vague_attr=(
            r"(?i)\b(?:стоит отметить,\s*что|играет ключевую роль|эксперты считают|богатый гобелен)\b",
        ),
        lexa_terms=(
            r"(?i)\bпогрузиться\b", r"(?i)\bотмечать\b", r"(?i)\bключевой\b",
            r"(?i)\bкроме того\b", r"(?i)\bважность\b", r"(?i)\bбезусловно\b",
        ),
    ),
    "pl": Tier3Spec(
        negative_contrast=(
            r"(?i)\bnie tylko\b[^.!?\n]{1,100}\bale także\b",
        ),
        meta_preview_or_closer=(
            r"(?i)\bw tym artykule\b[^.!?\n]{1,80}\b(?:przyjrzymy się|omówimy|zbadamy)\b",
            r"(?i)\b(?:podsumowując|na końcu dnia|rezygnując z)\b",
        ),
        calque_or_vague_attr=(
            r"(?i)\b(?:warto zauważyć,\s*że|krajobraz technologiczny|odgrywa kluczową rolę|eksperci uważają|z jednej strony\b[^.!?\n]{1,80}\bz drugiej jednak strony)\b",
        ),
        lexa_terms=(
            r"(?i)\bzanurzmy się\b", r"(?i)\bkluczowy\b", r"(?i)\btransparentność\b",
            r"(?i)\bpodkreślić\b", r"(?i)\bponadto\b",
        ),
    ),
    "nl": Tier3Spec(
        negative_contrast=(
            r"(?i)\bniet alleen\b[^.!?\n]{1,100}\bmaar ook\b",
        ),
        meta_preview_or_closer=(
            r"(?i)\bin dit artikel\b[^.!?\n]{1,80}\b(?:bekijken we|duiken we|bespreken we)\b",
            r"(?i)\b(?:concluderend|kortom|alles bij elkaar)\b",
        ),
        calque_or_vague_attr=(
            r"(?i)\b(?:het is belangrijk op te merken|van cruciaal belang|speelt een cruciale rol|diepe duik)\b",
        ),
        lexa_terms=(
            r"(?i)\bdaarnaast\b", r"(?i)\bbenadrukken\b", r"(?i)\bcruciaal\b",
            r"(?i)\blandschap\b", r"(?i)\bnaadloos\b",
        ),
    ),
    "sv": Tier3Spec(
        negative_contrast=(
            r"(?i)\binte bara\b[^.!?\n]{1,100}\butan också\b",
        ),
        meta_preview_or_closer=(
            r"(?i)\bi den här artikeln\b[^.!?\n]{1,80}\b(?:utforskar vi|går vi igenom|tittar vi)\b",
            r"(?i)\b(?:sammanfattningsvis|avslutningsvis|i slutändan)\b",
        ),
        calque_or_vague_attr=(
            r"(?i)\b(?:det är värt att notera|spelar en avgörande roll|experter menar|dyka ner i)\b",
        ),
        lexa_terms=(
            r"(?i)\bavgörande\b", r"(?i)\blandskap\b", r"(?i)\bdessutom\b",
            r"(?i)\bbetona\b", r"(?i)\bsömlös\b",
        ),
    ),
    "ar": Tier3Spec(
        negative_contrast=(
            r"لا يقتصر الأمر على[^.!؟\n]{1,100}بل",
            r"ليس فقط[^.!؟\n]{1,80}وإنما",
        ),
        meta_preview_or_closer=(
            r"(?:في هذا المقال|سنتناول في هذا المقال|دعونا نستكشف)",
            r"(?:في الختام|ختام[اًا]|خلاصة القول)",
        ),
        calque_or_vague_attr=(
            r"(?:في عالم اليوم المتسارع|يلعب دوراً محورياً|يرى الخبراء|من الجدير بالذكر)",
        ),
        lexa_terms=(
            r"علاوة على ذلك", r"شَدَّد|شدد", r"أَكَّد|أكد", r"تَعزِيز|تعزيز",
            r"محوري", r"كما\s",
        ),
    ),
    "fa": Tier3Spec(
        negative_contrast=(
            r"نه تنها[^.!؟\n]{1,100}بلکه",
        ),
        meta_preview_or_closer=(
            r"(?:در این مقاله به|در ادامه بررسی می‌کنیم)",
            r"(?:در نتیجه|در پایان|به طور خلاصه)",
        ),
        calque_or_vague_attr=(
            r"(?:در چشم‌?انداز امروز|نقش حیاتی ایفا می‌کند|شایان ذکر است که|کارشناسان بر این باورند)",
        ),
        lexa_terms=(
            r"علاوه بر این", r"تأکید", r"بهره\u200c?گیری", r"چشم\u200c?انداز", r"حیاتی",
        ),
    ),
    "he": Tier3Spec(
        negative_contrast=(
            r"לא רק[^.!?\n]{1,90}אלא גם",
        ),
        meta_preview_or_closer=(
            r"(?:במאמר זה נסקור|במדריך זה נבחן)",
            r"(?:לסיכום|בסופו של דבר)",
        ),
        calque_or_vague_attr=(
            r"(?:ראוי לציין|ממלא תפקיד מרכזי|מומחים סבורים|נוף הטכנולוגי)",
        ),
        lexa_terms=(
            r"בנוסף", r"קריטי", r"להדגיש", r"מרתק", r"מורכב",
        ),
    ),
    "tr": Tier3Spec(
        negative_contrast=(
            r"(?i)\byalnızca\b[^.!?\n]{1,90}\bdeğil,\s*aynı zamanda\b",
            r"(?i)\bsadece\b[^.!?\n]{1,90}\bdeğil,\s*aynı zamanda\b",
        ),
        meta_preview_or_closer=(
            r"(?i)\bbu makalede\b[^.!?\n]{1,80}\b(?:inceleyeceğiz|ele alacağız|keşfedeceğiz)\b",
            r"(?i)\b(?:sonuç olarak|özetlemek gerekirse)\b",
        ),
        calque_or_vague_attr=(
            r"(?i)\b(?:unutulmamalıdır ki|şu bir gerçektir ki|büyük önem taşımaktadır|uzmanlar\b[^.!?\n]{1,50}\bbelirtmektedir)\b",
        ),
        lexa_terms=(
            r"(?i)\bayrıca\b", r"(?i)\bözellikle\b", r"(?i)\bderinlemesine\b",
            r"(?i)\bönemli bir rol\b", r"(?i)\bkritik\b",
        ),
    ),
    "hi": Tier3Spec(
        negative_contrast=(
            r"न केवल[^।.!?\n]{1,90}बल्कि",
            r"केवल[^।.!?\n]{1,80}ही नहीं[,\s]*बल्कि",
        ),
        meta_preview_or_closer=(
            r"(?:इस लेख में हम|आज हम इस बारे में जानेंगे)",
            r"(?:निष्कर्षतः|संक्षेप में|अंततः)",
        ),
        calque_or_vague_attr=(
            r"(?:यह ध्यान देने योग्य है कि|महत्वपूर्ण भूमिका निभाता है|विशेषज्ञों का मानना है)",
        ),
        lexa_terms=(
            r"समग्र", r"परिदृश्य", r"इसके अलावा", r"गहराई से", r"अत्यंत महत्वपूर्ण",
        ),
    ),
    "id": Tier3Spec(
        negative_contrast=(
            r"(?i)\bbukan sekadar\b[^.!?\n]{1,90}\bmelainkan\b",
            r"(?i)\btidak hanya\b[^.!?\n]{1,90}\btetapi juga\b",
        ),
        meta_preview_or_closer=(
            r"(?i)\bdalam artikel ini\b[^.!?\n]{1,80}\b(?:kita akan membahas|mari kita telaah)\b",
            r"(?i)\b(?:kesimpulannya|pada akhirnya)\b",
        ),
        calque_or_vague_attr=(
            r"(?i)\b(?:dalam lanskap yang terus berkembang|memainkan peran penting|patut dicatat bahwa|para ahli berpendapat)\b",
        ),
        lexa_terms=(
            r"(?i)\bmenyelami\b", r"(?i)\bnamun\b", r"(?i)\bselain itu\b",
            r"(?i)\bmeskipun\b", r"(?i)\bkrusial\b",
        ),
    ),
    "vi": Tier3Spec(
        negative_contrast=(
            r"(?i)\bkhông chỉ\b[^.!?\n]{1,90}\bmà còn\b",
        ),
        meta_preview_or_closer=(
            r"(?i)\btrong bài viết này\b[^.!?\n]{1,80}\b(?:chúng ta sẽ khám phá|cùng tìm hiểu)\b",
            r"(?i)\b(?:tóm lại|nhìn chung|kết luận lại)\b",
        ),
        calque_or_vague_attr=(
            r"(?i)\b(?:đáng chú ý|đóng vai trò quan trọng|bức tranh toàn cảnh|các chuyên gia cho rằng)\b",
        ),
        lexa_terms=(
            r"(?i)\bngoài ra\b", r"(?i)\bquan trọng\b", r"(?i)\btoàn diện\b",
            r"(?i)\bsâu sắc\b", r"(?i)\bnhấn mạnh\b",
        ),
    ),
    "th": Tier3Spec(
        negative_contrast=(
            r"ไม่เพียงแต่[^.!?\n]{1,80}แต่ยัง",
        ),
        meta_preview_or_closer=(
            r"(?:ในบทความนี้เราจะมา|บทความนี้จะพาไป)",
            r"(?:กล่าวโดยสรุป|โดยสรุปแล้ว)",
        ),
        calque_or_vague_attr=(
            r"(?:แม้จะมี[^.!?\n]{1,80}แต่ยังต้องเผชิญกับความท้าทาย|มีบทบาทสำคัญ|เป็นที่น่าสังเกตว่า|ผู้เชี่ยวชาญโต้แย้ง)",
        ),
        lexa_terms=(
            r"นอกจากนี้", r"โดยเฉพาะอย่างยิ่ง", r"สำคัญอย่างยิ่ง", r"เจาะลึก",
        ),
    ),
}
TIER3_SPECS["de-CH"] = TIER3_SPECS["de"]


@dataclass
class Finding:
    tier: int
    rule_id: str
    severity: str
    line: int
    match: str
    message: str
    suggestion: str | None = None

    def to_dict(self) -> dict[str, object]:
        item: dict[str, object] = {
            "tier": self.tier,
            "rule_id": self.rule_id,
            "severity": self.severity,
            "line": self.line,
            "match": self.match,
            "message": self.message,
        }
        if self.suggestion is not None:
            item["suggestion"] = self.suggestion
        return item


@dataclass
class SubthresholdSignal:
    line: int
    families: list[str] = field(default_factory=list)
    lexa_hits: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return {
            "line": self.line,
            "families": self.families,
            "lexa_hits": self.lexa_hits,
        }


def normalize_locale(raw: str | None) -> str | None:
    if raw is None:
        return None
    key = raw.strip().lower().replace("_", "-")
    return LOCALE_ALIASES.get(key)


def _blank_range(buf: list[str], start: int, end: int, fill: str) -> None:
    for idx in range(start, end):
        if buf[idx] != "\n":
            buf[idx] = fill


def _mask_frontmatter_and_fences(text: str) -> tuple[str, list[bool]]:
    """Mask optional YAML frontmatter and fenced code blocks while preserving line numbers."""
    lines = text.splitlines(keepends=True)
    in_ignored = [False] * len(lines)

    # Leading YAML frontmatter check
    if lines and lines[0].rstrip("\r\n") == "---":
        close_idx = None
        has_key = False
        limit = min(len(lines), 50)
        for i in range(1, limit):
            stripped = lines[i].rstrip("\r\n")
            if stripped == "---":
                close_idx = i
                break
            if ":" in stripped:
                has_key = True
        if close_idx is not None and has_key:
            for i in range(0, close_idx + 1):
                in_ignored[i] = True

    fence_char = ""
    fence_len = 0
    for i, line in enumerate(lines):
        if in_ignored[i]:
            continue
        stripped = line.lstrip(" ")
        m = re.match(r"^(`{3,}|~{3,})", stripped)
        if m:
            marker = m.group(1)
            if not fence_char:
                fence_char = marker[0]
                fence_len = len(marker)
                in_ignored[i] = True
                continue
            if marker[0] == fence_char and len(marker) >= fence_len and stripped.strip() == marker:
                in_ignored[i] = True
                fence_char = ""
                fence_len = 0
                continue
        if fence_char:
            in_ignored[i] = True

    out_lines: list[str] = []
    for i, line in enumerate(lines):
        if not in_ignored[i]:
            out_lines.append(line)
        else:
            ending = "\n" if line.endswith("\n") else ""
            out_lines.append((" " * (len(line) - len(ending))) + ending)
    return "".join(out_lines), in_ignored


def mask_markdown(text: str, *, strip_quotes: bool = False) -> tuple[str, str]:
    """Return (prose_masked, trailer_masked) with identical char offsets and line breaks.

    prose_masked masks frontmatter, fenced code, optional blockquotes/<details>,
    HTML comments, inline code, link destinations, and bare URLs.
    trailer_masked masks frontmatter, fenced code, optional blockquotes/<details>,
    and inline code, keeping HTML comments readable for agent trailers.
    """
    base, _ = _mask_frontmatter_and_fences(text)
    buf = list(base)

    # Mask quoted user issue blocks (`<details>...</details>` and `> ...` lines) when enabled.
    if strip_quotes:
        for m in re.finditer(r"(?is)<details\b[^>]*>.*?</details>", "".join(buf)):
            _blank_range(buf, m.start(), m.end(), " ")
        for m in re.finditer(r"(?m)^[ \t]*>.*$", "".join(buf)):
            _blank_range(buf, m.start(), m.end(), " ")

    # Mask inline code spans before comments for trailer visibility.
    def _mask_inline_code(target_buf: list[str]) -> None:
        s = "".join(target_buf)
        i = 0
        n = len(s)
        while i < n:
            if s[i] == "`":
                run = 1
                while i + run < n and s[i + run] == "`":
                    run += 1
                close = s.find("`" * run, i + run)
                if close != -1 and "\n\n" not in s[i + run:close]:
                    _blank_range(target_buf, i, close + run, MASK_CHAR)
                    i = close + run
                    continue
                i += run
            else:
                i += 1

    _mask_inline_code(buf)
    trailer_masked = "".join(buf)

    # Mask HTML comments, Markdown link destinations, and bare URLs for prose/tier scanning.
    for m in re.finditer(r"(?s)<!--.*?-->", "".join(buf)):
        _blank_range(buf, m.start(), m.end(), " ")

    # Mask `(url)` in `[text](url)` and reference definitions `[id]: url`.
    for m in re.finditer(r"(!?\[[^\]\n]*\])\(([^)\n]+)\)", "".join(buf)):
        _blank_range(buf, m.start(2) - 1, m.end(2) + 1, MASK_CHAR)
    for m in re.finditer(r"(?m)^[ \t]{0,3}\[[^\]\n]+\]:[ \t]*(\S+).*$", "".join(buf)):
        _blank_range(buf, m.start(), m.end(), " ")
    for m in re.finditer(r"https?://[^\s)>\]]+", "".join(buf)):
        _blank_range(buf, m.start(), m.end(), MASK_CHAR)

    return "".join(buf), trailer_masked


def detect_locale(prose_masked: str) -> tuple[str, str]:
    """Infer (locale, confidence) from prose text without code/URLs/quotes."""
    clean = prose_masked.replace(MASK_CHAR, " ")
    hangul = len(re.findall(r"[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]", clean))
    kana = len(re.findall(r"[\u3040-\u309F\u30A0-\u30FF\u31F0-\u31FF]", clean))
    hanzi = len(re.findall(r"[\u4E00-\u9FFF]", clean))
    arabic_all = len(re.findall(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]", clean))
    hebrew = len(re.findall(r"[\u0590-\u05FF]", clean))
    devanagari = len(re.findall(r"[\u0900-\u097F]", clean))
    thai = len(re.findall(r"[\u0E00-\u0E7F]", clean))
    cyrillic = len(re.findall(r"[\u0400-\u04FF]", clean))
    latin = len(re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿĀ-žḀ-ỿ]", clean))

    non_latin_total = hangul + kana + hanzi + arabic_all + hebrew + devanagari + thai + cyrillic
    weighted_non_latin = (hangul + kana + hanzi + thai) * 3 + (arabic_all + hebrew + devanagari + cyrillic) * 2

    if non_latin_total > 0 and weighted_non_latin >= max(latin, 1):
        # Rank distinct non-Latin scripts cleanly.
        cjk_total = kana + hanzi
        counts: list[tuple[int, str]] = [
            (hangul * 2, "ko"),
            (cjk_total, "cjk"),
            (arabic_all, "arab"),
            (hebrew, "he"),
            (devanagari, "hi"),
            (thai, "th"),
            (cyrillic, "ru"),
        ]
        counts.sort(reverse=True)
        top_score, top_bucket = counts[0]
        if top_score > 0:
            conf = "high" if top_score >= 12 else "medium"
            if top_bucket == "cjk":
                if kana >= 2 or (hanzi > 0 and kana * 5 >= hanzi):
                    return "ja", "high" if (kana >= 6 or cjk_total >= 15) else "medium"
                trad_hits = sum(1 for ch in clean if ch in TRAD_UNIQUE_CHARS)
                simp_hits = sum(1 for ch in clean if ch in SIMP_UNIQUE_CHARS)
                if trad_hits > simp_hits:
                    return "zh-TW", "high" if trad_hits >= 2 else "medium"
                if simp_hits > trad_hits:
                    return "zh-CN", "high" if simp_hits >= 2 else "medium"
                return "zh-CN", "low"
            if top_bucket == "arab":
                persian_char_hits = sum(1 for ch in clean if ch in PERSIAN_UNIQUE_CHARS or ch in PERSIAN_ALEF_YEH)
                persian_char_hits += clean.count("\u200C") * 2
                arabic_char_hits = sum(1 for ch in clean if ch in ARABIC_UNIQUE_CHARS)
                tokens = re.findall(r"[\u0600-\u06FF\u200C]+", clean)
                fa_sw = sum(1 for tok in tokens if tok in PERSIAN_STOPWORDS)
                ar_sw = sum(1 for tok in tokens if tok in ARABIC_STOPWORDS)
                fa_score = persian_char_hits * 2 + fa_sw * 4
                ar_score = arabic_char_hits * 2 + ar_sw * 4
                if fa_score > ar_score:
                    return "fa", conf
                return "ar", conf
            return top_bucket, conf

    # Latin-script scoring using diacritics + function words.
    tokens = re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿĀ-žḀ-ỿ]+", clean.lower())
    if not tokens:
        return "en", "low"

    scores: dict[str, float] = {lang: 0.0 for lang in LATIN_STOPWORDS}
    for tok in tokens:
        for lang, weights in LATIN_STOPWORDS.items():
            if tok in weights:
                scores[lang] += weights[tok]

    # Diacritic boosts (weighted carefully so single loanwords never dominate).
    scores["vi"] += len(re.findall(r"[ăâđêôơưàáảãạằắẳẵặầấẩẫậèéẻẽẹềếểễệìíỉĩịòóỏõọồốổỗộờớởỡợùúủũụừứửữựỳýỷỹỵ]", clean.lower())) * 2.5
    scores["tr"] += len(re.findall(r"[ğışç]", clean.lower())) * 2.0 + clean.count("İ") * 3.0
    scores["pl"] += len(re.findall(r"[ąćęłńśźż]", clean.lower())) * 2.5
    scores["de"] += clean.count("ß") * 5.0 + len(re.findall(r"[äöü]", clean.lower())) * 1.6
    scores["es"] += (clean.count("ñ") + clean.count("¿") + clean.count("¡")) * 3.5 + len(re.findall(r"[áéíóú]", clean.lower())) * 0.6
    scores["pt-BR"] += (clean.count("ã") + clean.count("õ")) * 3.5 + len(re.findall(r"[çáéêóôà]", clean.lower())) * 0.5
    scores["fr"] += len(re.findall(r"[àâèéêëîïôùûüçœ]", clean.lower())) * 0.8 + len(re.findall(r"\b(?:c|d|l|qu|n|j|s)['’][a-zà-ÿ]", clean.lower())) * 2.5
    scores["sv"] += clean.lower().count("å") * 3.5 + len(re.findall(r"[äö]", clean.lower())) * 1.4
    scores["nl"] += len(re.findall(r"\b[a-z]*ij[a-z]*\b", clean.lower())) * 1.0

    # Small prior tiebreak on common English prose tokens so pure code identifiers aren't misread.
    ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    best_lang, best_score = ranked[0]
    second_score = ranked[1][1] if len(ranked) > 1 else 0.0

    if best_score < 2.0:
        return "en", "low"

    if best_lang == "pt-BR":
        pt_pt_hits = len(PT_PT_MARKERS.findall(clean))
        pt_br_hits = len(PT_BR_MARKERS.findall(clean))
        if pt_pt_hits > pt_br_hits:
            best_lang = "pt-PT"

    margin = best_score - second_score
    if best_score >= 8.0 and margin >= 3.0:
        conf = "high"
    elif best_score >= 4.0 and margin >= 1.2:
        conf = "medium"
    else:
        conf = "low"
    return best_lang, conf


def _line_of(newline_offsets: list[int], pos: int) -> int:
    return bisect_right(newline_offsets, pos) + 1


def _first_nonempty_line(text: str) -> tuple[int, str] | None:
    for idx, line in enumerate(text.splitlines(), start=1):
        stripped = line.replace(MASK_CHAR, " ").strip()
        if stripped:
            return idx, stripped
    return None


def _is_expected_language_mismatch(detected: str, expected: str) -> bool:
    if detected == expected:
        return False
    # Base/variety pairs are governed by Tier 2 variety checks rather than Tier 1 override.
    compatible_pairs = ({"de", "de-CH"}, {"pt-BR", "pt-PT"})
    for group in compatible_pairs:
        if detected in group and expected in group:
            return False
    return True


def _check_tier1(
    *,
    prose_masked: str,
    trailer_masked: str,
    locale: str,
    detected_locale: str,
    expected_locale: str | None,
    locale_confidence: str,
    medium: str,
    diff_chars: int | None,
    newlines: list[int],
) -> list[Finding]:
    findings: list[Finding] = []
    prose_clean = prose_masked.replace(MASK_CHAR, " ")

    # 1. Sycophancy opener on first non-empty line
    first = _first_nonempty_line(prose_clean)
    if first is not None:
        line_no, first_text = first
        # Skip markdown heading prefix when inspecting opening phrase
        probe = re.sub(r"^#{1,6}\s+", "", first_text)
        m = SYCOPHANCY_OPENER_RE.match(probe)
        if m:
            findings.append(
                Finding(
                    tier=1,
                    rule_id="T1_SYCOPHANCY_OPENER",
                    severity="error",
                    line=line_no,
                    match=m.group(0).strip(),
                    message="Sycophantic or robotic praise opener detected.",
                    suggestion="Delete the opener and lead directly with the answer or fact.",
                )
            )

    # 2. Chatbot closing/framing residue
    seen_chatbot: set[tuple[int, str]] = set()
    for _, pattern in CHATBOT_RESIDUE_PATTERNS:
        for m in re.finditer(pattern, prose_clean):
            ln = _line_of(newlines, m.start())
            snippet = m.group(0).strip()
            key = (ln, snippet.lower())
            if key in seen_chatbot:
                continue
            seen_chatbot.add(key)
            findings.append(
                Finding(
                    tier=1,
                    rule_id="T1_CHATBOT_RESIDUE",
                    severity="error",
                    line=ln,
                    match=snippet,
                    message="Chatbot conversational residue or persona framing detected.",
                    suggestion="Remove boilerplate closing/apology text and end with facts or next steps.",
                )
            )

    # 3. Emoji bullets or headings
    for m in EMOJI_BULLET_OR_HEADING_RE.finditer(prose_clean):
        findings.append(
            Finding(
                tier=1,
                rule_id="T1_EMOJI_BULLET",
                severity="error",
                line=_line_of(newlines, m.start()),
                match=m.group(0).strip(),
                message="Decorative emoji leading a bullet item or heading.",
                suggestion="Remove the leading emoji.",
            )
        )

    # 4. Bold-colon bullets (warn at 1-2, error at >= 3)
    bold_matches = list(BOLD_COLON_BULLET_RE.finditer(prose_clean))
    if bold_matches:
        sev = "error" if len(bold_matches) >= 3 else "warning"
        for m in bold_matches:
            findings.append(
                Finding(
                    tier=1,
                    rule_id="T1_BOLD_COLON_BULLET",
                    severity=sev,
                    line=_line_of(newlines, m.start()),
                    match=m.group(0).strip(),
                    message=f"Bolded colon lead-in in bullet list ({len(bold_matches)} in document).",
                    suggestion="Convert repeated '**Label:**' bullets into plain prose or '**Lead-in.** Detail.'.",
                )
            )

    # 5. Agent trailers & review-bot inserted headings
    trailer_clean = trailer_masked.replace(MASK_CHAR, " ")
    trailer_sev = "error" if medium in {"docs", "blog", "commit"} else "warning"
    for pat in AGENT_TRAILER_PATTERNS:
        for m in pat.finditer(trailer_clean):
            findings.append(
                Finding(
                    tier=1,
                    rule_id="T1_AGENT_TRAILER",
                    severity=trailer_sev,
                    line=_line_of(newlines, m.start()),
                    match=m.group(0).strip(),
                    message="Agent attribution trailer or review-bot inserted heading detected.",
                    suggestion="Remove unsolicited agent trailers or foreign bot headers.",
                )
            )

    # 6. PR English heading leak in non-English PRs
    if medium == "pr" and locale != "en":
        for m in PR_ENGLISH_HEADING_RE.finditer(prose_clean):
            findings.append(
                Finding(
                    tier=1,
                    rule_id="T1_PR_ENGLISH_HEADING_LEAK",
                    severity="error",
                    line=_line_of(newlines, m.start()),
                    match=m.group(0).strip(),
                    message=f"English PR heading leaked into {locale} PR body.",
                    suggestion=f"Translate heading into {locale}.",
                )
            )

    # 7. PR length bloat vs diff size
    if medium == "pr" and diff_chars is not None:
        authored_chars = len(re.sub(r"\s+", " ", prose_clean).strip())
        err_limit = max(1000, diff_chars * 8)
        warn_limit = max(600, diff_chars * 5)
        if authored_chars > err_limit:
            findings.append(
                Finding(
                    tier=1,
                    rule_id="T1_PR_BLOAT",
                    severity="error",
                    line=1,
                    match=f"{authored_chars} authored chars vs {diff_chars} diff chars",
                    message=f"PR body ({authored_chars} chars) severely exceeds diff scale threshold ({err_limit}).",
                    suggestion="Trim redundant checklists, comparison tables, and restatements of the diff.",
                )
            )
        elif authored_chars > warn_limit:
            findings.append(
                Finding(
                    tier=1,
                    rule_id="T1_PR_BLOAT",
                    severity="warning",
                    line=1,
                    match=f"{authored_chars} authored chars vs {diff_chars} diff chars",
                    message=f"PR body ({authored_chars} chars) exceeds diff scale threshold ({warn_limit}).",
                    suggestion="Keep the PR summary proportional to the diff.",
                )
            )

    # 8. Expected-language override detection
    if (
        expected_locale is not None
        and _is_expected_language_mismatch(detected_locale, expected_locale)
        and locale_confidence in {"medium", "high"}
    ):
        findings.append(
            Finding(
                tier=1,
                rule_id="T1_LANGUAGE_OVERRIDE",
                severity="error",
                line=1,
                match=f"detected={detected_locale}, expected={expected_locale}",
                message=f"Output language ({detected_locale}) overrides expected language ({expected_locale}).",
                suggestion=f"Rewrite entirely in {expected_locale} without system-prompt language leakage.",
            )
        )

    # 9. Deliverable wrapper / self-narration about editing or drafting
    seen_wrapper: set[tuple[int, str]] = set()
    for pat in META_PREAMBLE_WRAPPER_PATTERNS:
        for m in pat.finditer(prose_clean):
            ln = _line_of(newlines, m.start())
            snippet = m.group(0).strip()
            key = (ln, snippet.lower())
            if key in seen_wrapper:
                continue
            seen_wrapper.add(key)
            findings.append(
                Finding(
                    tier=1,
                    rule_id="T1_META_PREAMBLE_WRAPPER",
                    severity="error",
                    line=ln,
                    match=snippet,
                    message="Self-referential deliverable wrapper or process narration detected.",
                    suggestion="Delete meta-commentary about writing or editing and deliver the content directly.",
                )
            )

    # 10. Unsolicited self-explanatory metadata banners (reading time, audience, SEO, method notes)
    meta_block_sev = "error" if medium in {"blog", "reply", "commit"} else "warning"
    for m in SELF_EXPLANATORY_META_BLOCK_RE.finditer(prose_clean):
        snippet = m.group(0).lstrip(" \t>*-·|•").strip()
        findings.append(
            Finding(
                tier=1,
                rule_id="T1_SELF_EXPLANATORY_META_BLOCK",
                severity=meta_block_sev,
                line=_line_of(newlines, m.start()),
                match=snippet,
                message="Unsolicited self-explanatory metadata field (reading time, audience, SEO, or method note).",
                suggestion="Remove unrequested editorial metadata unless the target platform or user explicitly asked for it.",
            )
        )

    # 11. Self-explanatory framing labels and pacing theater (warn at 1, error at >= 2)
    framing_hits: list[tuple[int, str]] = []
    for pat in (META_FRAMING_LABEL_RE, META_PACING_THEATER_RE):
        for m in pat.finditer(prose_clean):
            framing_hits.append((_line_of(newlines, m.start()), m.group(0).strip()))
    if framing_hits:
        framing_sev = "error" if len(framing_hits) >= 2 else "warning"
        for ln, snippet in framing_hits:
            findings.append(
                Finding(
                    tier=1,
                    rule_id="T1_META_FRAMING_LABEL",
                    severity=framing_sev,
                    line=ln,
                    match=snippet,
                    message=f"Self-explanatory framing label or pacing signposting detected ({len(framing_hits)} in document).",
                    suggestion="State the substance directly instead of announcing takeaways or narrating section transitions.",
                )
            )

    # 12. Leftover editorial/generation placeholders and word-count annotations
    for m in META_PLACEHOLDER_RE.finditer(prose_clean):
        findings.append(
            Finding(
                tier=1,
                rule_id="T1_META_PLACEHOLDER",
                severity="error",
                line=_line_of(newlines, m.start()),
                match=m.group(0).strip(),
                message="Editorial placeholder or self-annotated word/time count left inside content.",
                suggestion="Replace with real content or remove the placeholder before publishing.",
            )
        )

    return findings


def _check_title_case_headings(prose_clean: str, newlines: list[int], locale: str, findings: list[Finding]) -> None:
    for m in re.finditer(r"(?m)^[ \t]{0,3}#{1,6}[ \t]+(.+)$", prose_clean):
        heading = m.group(1).strip()
        words = re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿĀ-žḀ-ỿ-]+", heading)
        if len(words) < 4:
            continue
        non_initial = words[1:]
        content_words = [w for w in non_initial if w.lower() not in LATIN_SMALL_FUNC_WORDS and not w.isupper()]
        if len(content_words) < 2:
            continue
        title_cased = sum(1 for w in content_words if w[0].isupper() and len(w) >= 2 and w[1].islower())
        if title_cased == len(content_words):
            findings.append(
                Finding(
                    tier=2,
                    rule_id="T2_TITLE_CASE_HEADING",
                    severity="warning",
                    line=_line_of(newlines, m.start()),
                    match=heading,
                    message=f"English Title Case heading detected in {locale} prose.",
                    suggestion="Use sentence case for headings.",
                )
            )


def _check_em_dash_density(
    prose_clean: str, newlines: list[int], threshold: int, findings: list[Finding], message: str
) -> None:
    matches = list(re.finditer(r"—", prose_clean))
    if len(matches) >= threshold:
        findings.append(
            Finding(
                tier=2,
                rule_id="T2_EM_DASH_DENSITY",
                severity="warning",
                line=_line_of(newlines, matches[0].start()),
                match=f"{len(matches)} em-dashes",
                message=message,
                suggestion="Replace excessive em-dashes with commas, periods, or locale-standard dashes.",
            )
        )


def _check_tier2(prose_masked: str, locale: str, medium: str, newlines: list[int]) -> list[Finding]:
    findings: list[Finding] = []
    prose_clean = prose_masked.replace(MASK_CHAR, " ")

    if locale == "en":
        if medium in {"docs", "pr", "commit"}:
            for m in CURLY_QUOTES_RE.finditer(prose_clean):
                findings.append(
                    Finding(
                        tier=2,
                        rule_id="T2_EN_CURLY_QUOTES",
                        severity="warning",
                        line=_line_of(newlines, m.start()),
                        match=m.group(0),
                        message=f"Curly typographic quote in English {medium}.",
                        suggestion="Use straight ASCII quotes (' and \").",
                    )
                )
        _check_em_dash_density(
            prose_clean, newlines, 3, findings, "High em-dash density (>= 3) in English prose."
        )

    elif locale == "ko":
        if medium in {"reply", "pr", "docs"}:
            for m in re.finditer(r"[「」]", prose_clean):
                findings.append(
                    Finding(
                        tier=2,
                        rule_id="T2_KO_CORNER_BRACKETS",
                        severity="warning",
                        line=_line_of(newlines, m.start()),
                        match=m.group(0),
                        message=f"Decorative corner bracket ({m.group(0)}) in Korean {medium}.",
                        suggestion="Use plain names or standard quotes instead of 「」.",
                    )
                )
        hap_matches = [
            m
            for m in re.finditer(r"[가-힣]+니다(?=[.!?\s]|$)", prose_clean)
            if (
                m.group(0).endswith("습니다")
                or (len(m.group(0)) >= 3 and 0xAC00 <= ord(m.group(0)[-3]) <= 0xD7A3 and (ord(m.group(0)[-3]) - 0xAC00) % 28 == 17)
            )
        ]
        haeyo_matches = list(
            re.finditer(
                r"[가-힣]+(?:해요|예요|이에요|네요|군요|거든요|잖아요|어요|아요|워요|져요|돼요|여요|봐요|줘요|할게요|볼게요|드릴게요|할까요|볼까요|나요|죠)(?=[.!?](?:\s|$)|$)",
                prose_clean,
            )
        )
        haera_matches = list(
            re.finditer(r"[가-힣]+(?:한다|된다|이다|았다|었다|였다|겠다)(?=[.!?](?:\s|$)|$)", prose_clean)
        )
        active_styles = []
        if hap_matches:
            active_styles.append(("합니다체", hap_matches))
        if haeyo_matches:
            active_styles.append(("해요체", haeyo_matches))
        if len(haera_matches) >= 2:
            active_styles.append(("해라체", haera_matches))
        if len(active_styles) >= 2:
            first_match = active_styles[1][1][0]
            names = " + ".join(s[0] for s in active_styles)
            findings.append(
                Finding(
                    tier=2,
                    rule_id="T2_KO_REGISTER_MIX",
                    severity="warning",
                    line=_line_of(newlines, first_match.start()),
                    match=first_match.group(0),
                    message=f"Mixed Korean speech levels detected ({names}).",
                    suggestion="Keep one consistent register across the document.",
                )
            )
        _check_em_dash_density(
            prose_clean, newlines, 3, findings, "High em-dash density (>= 3) in Korean prose."
        )

    elif locale == "ja":
        for m in re.finditer(r"[\u3040-\u30FF\u4E00-\u9FFF][!?]", prose_clean):
            findings.append(
                Finding(
                    tier=2,
                    rule_id="T2_JA_HALFWIDTH_PUNCT",
                    severity="warning",
                    line=_line_of(newlines, m.start()),
                    match=m.group(0),
                    message="Half-width ASCII ! or ? attached to Japanese text.",
                    suggestion="Use full-width ！ / ？ or end technical sentences with 。.",
                )
            )
        for m in re.finditer(r"然し", prose_clean):
            findings.append(
                Finding(
                    tier=2,
                    rule_id="T2_JA_RARE_KANJI_CONJ",
                    severity="warning",
                    line=_line_of(newlines, m.start()),
                    match=m.group(0),
                    message="Uncommon kanji conjunction 然し strongly correlates with Japanese LLM prose.",
                    suggestion="Replace with しかし or restructure without the conjunction.",
                )
            )
        _check_em_dash_density(
            prose_clean, newlines, 2, findings, "Repeated em-dash (>= 2) in Japanese prose."
        )

    elif locale in {"zh-CN", "zh-TW"}:
        # Use raw masked buffer (with MASK_CHAR preserved) so masked code spans cannot bridge CJK text.
        for m in re.finditer(r"[\u4E00-\u9FFF][,;][ \t]*[\u4E00-\u9FFF]", prose_masked):
            findings.append(
                Finding(
                    tier=2,
                    rule_id="T2_ZH_HALFWIDTH_PUNCT",
                    severity="warning",
                    line=_line_of(newlines, m.start()),
                    match=m.group(0),
                    message="Half-width ASCII punctuation between Chinese characters.",
                    suggestion="Use full-width CJK ， or ；.",
                )
            )
        if locale == "zh-TW":
            for term, (sev, taiwan_term) in ZHTW_MAINLAND_TERMS.items():
                for m in re.finditer(re.escape(term), prose_clean):
                    findings.append(
                        Finding(
                            tier=2,
                            rule_id="T2_ZHTW_MAINLAND_TERM",
                            severity=sev,
                            line=_line_of(newlines, m.start()),
                            match=term,
                            message=f"Mainland Chinese term '{term}' in zh-TW prose.",
                            suggestion=f"Replace with Taiwan standard '{taiwan_term}'.",
                        )
                    )
        _check_em_dash_density(
            prose_clean, newlines, 2, findings, f"Repeated em-dash (>= 2) in {locale} prose."
        )

    elif locale in {"de", "de-CH"}:
        for m in re.finditer(r"[A-Za-zÄÖÜäöüß][ \t]*—[ \t]*[A-Za-zÄÖÜäöüß]", prose_clean):
            findings.append(
                Finding(
                    tier=2,
                    rule_id="T2_DE_UNSPACED_EM_DASH",
                    severity="error",
                    line=_line_of(newlines, m.start()),
                    match=m.group(0),
                    message="English em-dash (—) used in German prose.",
                    suggestion="Use spaced en-dash ' – ' (Halbgeviertstrich) or comma/period.",
                )
            )
        sie_hits = list(re.finditer(r"\b(?:Sie|Ihnen|Ihr|Ihre|Ihrem|Ihren|Ihrer)\b", prose_clean))
        du_hits = list(re.finditer(r"\b(?:[Dd]u|[Dd]ir|[Dd]ich|[Dd]ein|[Dd]eine|[Dd]einen|[Dd]einem|[Ii]hr)\b", prose_clean))
        # Require capitalized Sie + lowercase du/dir/dich/dein to prevent 'ihr' ambiguity
        du_strict = [m for m in du_hits if m.group(0).lower() != "ihr"]
        if sie_hits and du_strict:
            findings.append(
                Finding(
                    tier=2,
                    rule_id="T2_DE_TV_MIX",
                    severity="warning",
                    line=_line_of(newlines, du_strict[0].start()),
                    match=f"{sie_hits[0].group(0)} vs {du_strict[0].group(0)}",
                    message="Mixed German T-V address (Sie and du) in the same text.",
                    suggestion="Keep either formal Sie or informal du throughout.",
                )
            )
        if locale == "de-CH":
            for m in re.finditer(r"ß", prose_clean):
                findings.append(
                    Finding(
                        tier=2,
                        rule_id="T2_DECH_ESZETT",
                        severity="warning",
                        line=_line_of(newlines, m.start()),
                        match="ß",
                        message="Eszett (ß) found in Swiss German (de-CH) text.",
                        suggestion="Replace ß with ss.",
                    )
                )

    elif locale == "fr":
        for m in re.finditer(r"(?:[A-Za-zÀ-ÖØ-öø-ÿœŒ](?=[!?;])|[A-Za-zÀ-ÖØ-öø-ÿœŒ]:(?=\s|$))", prose_masked):
            findings.append(
                Finding(
                    tier=2,
                    rule_id="T2_FR_DOUBLE_PUNCT_SPACE",
                    severity="warning",
                    line=_line_of(newlines, m.start()),
                    match=m.group(0),
                    message="Missing space before French double punctuation (; : ! ?).",
                    suggestion="Insert a non-breaking space (or space in Markdown) before ; : ! ?.",
                )
            )
        straight_apos = list(re.finditer(r"[A-Za-zÀ-ÖØ-öø-ÿœŒ]'[A-Za-zÀ-ÖØ-öø-ÿœŒ]", prose_clean))
        curly_apos = list(re.finditer(r"[A-Za-zÀ-ÖØ-öø-ÿœŒ]’[A-Za-zÀ-ÖØ-öø-ÿœŒ]", prose_clean))
        if straight_apos and curly_apos:
            findings.append(
                Finding(
                    tier=2,
                    rule_id="T2_FR_APOSTROPHE_MIX",
                    severity="warning",
                    line=_line_of(newlines, straight_apos[0].start()),
                    match=f"{straight_apos[0].group(0)} vs {curly_apos[0].group(0)}",
                    message="Mixed straight (') and typographic (’) apostrophes in French text.",
                    suggestion="Pick one apostrophe style consistently.",
                )
            )
        _check_title_case_headings(prose_clean, newlines, locale, findings)

    elif locale == "es":
        _check_title_case_headings(prose_clean, newlines, locale, findings)
        for m in re.finditer(
            r"(?<!^)(?<![.!?\n]\s)\b(?:Lunes|Martes|Miércoles|Jueves|Viernes|Sábado|Domingo|"
            r"Enero|Febrero|Marzo|Abril|Mayo|Junio|Julio|Agosto|Septiembre|Octubre|Noviembre|Diciembre)\b",
            prose_clean,
        ):
            findings.append(
                Finding(
                    tier=2,
                    rule_id="T2_ES_CAPITALIZATION",
                    severity="warning",
                    line=_line_of(newlines, m.start()),
                    match=m.group(0),
                    message="Capitalized day or month mid-sentence breaks RAE Spanish orthography.",
                    suggestion=f"Lowercase '{m.group(0).lower()}'.",
                )
            )
        _check_em_dash_density(
            prose_clean, newlines, 3, findings, "High em-dash density (>= 3) in Spanish prose."
        )

    elif locale == "pt-PT":
        for m in PT_BR_MARKERS.finditer(prose_clean):
            tok = m.group(0)
            sugg = PT_BR_TO_PT.get(tok.lower(), "Use European Portuguese construction (e.g., estar a + infinitivo)")
            findings.append(
                Finding(
                    tier=2,
                    rule_id="T2_PT_VARIETY_DRIFT",
                    severity="warning",
                    line=_line_of(newlines, m.start()),
                    match=tok,
                    message=f"Brazilian Portuguese form '{tok}' inside pt-PT prose.",
                    suggestion=sugg,
                )
            )

    elif locale == "pt-BR":
        for m in PT_PT_MARKERS.finditer(prose_clean):
            tok = m.group(0)
            sugg = PT_PT_TO_BR.get(tok.lower(), "Use Brazilian Portuguese equivalent")
            findings.append(
                Finding(
                    tier=2,
                    rule_id="T2_PT_VARIETY_DRIFT",
                    severity="warning",
                    line=_line_of(newlines, m.start()),
                    match=tok,
                    message=f"European Portuguese form '{tok}' inside pt-BR prose.",
                    suggestion=sugg,
                )
            )

    elif locale in {"it", "pl", "nl", "sv"}:
        for m in re.finditer(r"[A-Za-zÀ-ÖØ-öø-ÿĀ-ž]\s*—\s*[A-Za-zÀ-ÖØ-öø-ÿĀ-ž]", prose_clean):
            findings.append(
                Finding(
                    tier=2,
                    rule_id="T2_DASH_STYLE",
                    severity="warning",
                    line=_line_of(newlines, m.start()),
                    match=m.group(0),
                    message=f"Em-dash (—) used instead of spaced en-dash or comma in {locale} prose.",
                    suggestion="Use spaced en-dash ' – ', comma, or period.",
                )
            )
        _check_title_case_headings(prose_clean, newlines, locale, findings)

    elif locale == "ru":
        for m in re.finditer(r"[А-Яа-яЁё]—[А-Яа-яЁё]", prose_clean):
            findings.append(
                Finding(
                    tier=2,
                    rule_id="T2_RU_TYPOGRAPHY",
                    severity="warning",
                    line=_line_of(newlines, m.start()),
                    match=m.group(0),
                    message="Unspaced em-dash in Russian text.",
                    suggestion="Put spaces around the Russian dash ( — ).",
                )
            )
        if ("«" in prose_clean and re.search(r'"[^"\n]{2,}"', prose_clean)):
            ln = prose_clean.find('"')
            findings.append(
                Finding(
                    tier=2,
                    rule_id="T2_RU_TYPOGRAPHY",
                    severity="warning",
                    line=_line_of(newlines, ln),
                    match='«...» + "..."',
                    message="Mixed Russian guillemets («») and straight quotes (\") in prose.",
                    suggestion="Use «ёлочки» consistently as outer quotes.",
                )
            )
        _check_em_dash_density(
            prose_clean, newlines, 4, findings, "High em-dash density (>= 4) in Russian prose."
        )

    elif locale == "ar":
        for m in re.finditer(r"[\u0600-\u06FF][,;?](?=\s|$|[\u0600-\u06FF])", prose_masked):
            ch = m.group(0)[-1]
            repl = {",": "،", ";": "؛", "?": "؟"}[ch]
            findings.append(
                Finding(
                    tier=2,
                    rule_id="T2_AR_LATIN_PUNCT",
                    severity="error",
                    line=_line_of(newlines, m.start()),
                    match=m.group(0),
                    message=f"Latin punctuation '{ch}' attached to Arabic text.",
                    suggestion=f"Replace '{ch}' with Arabic '{repl}'.",
                )
            )
        if medium == "reply":
            for m in re.finditer(r"(?:علاوة على ذلك|من الجدير بالذكر|ختام[اًا]|في الختام)", prose_clean):
                findings.append(
                    Finding(
                        tier=2,
                        rule_id="T2_AR_DIGLOSSIA_REPLY",
                        severity="warning",
                        line=_line_of(newlines, m.start()),
                        match=m.group(0),
                        message="Hyper-formal broadcast MSA marker in conversational Arabic reply.",
                        suggestion="Use direct developer Arabic rather than editorial MSA clichés.",
                    )
                )

    elif locale == "fa":
        for bad, fixed in FA_ZWNJ_MAP.items():
            for m in re.finditer(rf"(?<![\u0600-\u06FF\u200C]){re.escape(bad)}(?![\u0600-\u06FF\u200C])", prose_clean):
                findings.append(
                    Finding(
                        tier=2,
                        rule_id="T2_FA_ZWNJ_OMISSION",
                        severity="error",
                        line=_line_of(newlines, m.start()),
                        match=bad,
                        message=f"Missing Persian ZWNJ (نیم‌فاصله) in '{bad}'.",
                        suggestion=fixed,
                    )
                )
        for m in re.finditer(r"[\u0600-\u06FF\u200C][,;?](?=\s|$|[\u0600-\u06FF])", prose_masked):
            ch = m.group(0)[-1]
            repl = {",": "،", ";": "؛", "?": "؟"}[ch]
            findings.append(
                Finding(
                    tier=2,
                    rule_id="T2_FA_LATIN_PUNCT",
                    severity="warning",
                    line=_line_of(newlines, m.start()),
                    match=m.group(0),
                    message=f"Latin punctuation '{ch}' in Persian text.",
                    suggestion=f"Replace '{ch}' with '{repl}'.",
                )
            )

    elif locale == "he":
        _check_em_dash_density(
            prose_clean, newlines, 2, findings, "Repeated em-dash (>= 2) in Hebrew prose."
        )

    elif locale == "tr":
        for bad, fixed in TR_FUSED_KI_MAP.items():
            for m in re.finditer(rf"(?i)\b{re.escape(bad)}\b", prose_clean):
                findings.append(
                    Finding(
                        tier=2,
                        rule_id="T2_TR_KI_SPACING",
                        severity="warning",
                        line=_line_of(newlines, m.start()),
                        match=m.group(0),
                        message=f"Turkish conjunction 'ki' fused into '{m.group(0)}'.",
                        suggestion=fixed,
                    )
                )
        _check_em_dash_density(
            prose_clean, newlines, 3, findings, "High em-dash density (>= 3) in Turkish prose."
        )

    elif locale == "hi":
        for m in re.finditer(r"[\u0900-\u097F]\.(?=\s|$)", prose_masked):
            findings.append(
                Finding(
                    tier=2,
                    rule_id="T2_HI_ASCII_PERIOD",
                    severity="warning",
                    line=_line_of(newlines, m.start()),
                    match=m.group(0),
                    message="ASCII period after Devanagari word (low-confidence caveat: common in mobile human typing).",
                    suggestion="Use Devanagari purna viram (।) in formal Hindi prose.",
                )
            )

    elif locale == "th":
        for m in re.finditer(r"แม้จะมี[^.!?\n]{1,100}แต่ยังต้องเผชิญกับความท้าทาย", prose_clean):
            findings.append(
                Finding(
                    tier=2,
                    rule_id="T2_TH_SCHEMATIC_OUTLOOK",
                    severity="warning",
                    line=_line_of(newlines, m.start()),
                    match=m.group(0),
                    message="Schematic Thai challenge/outlook boilerplate frame.",
                    suggestion="State the concrete trade-off or constraint directly.",
                )
            )
        _check_em_dash_density(
            prose_clean, newlines, 2, findings, "Repeated em-dash (>= 2) in Thai prose."
        )

    elif locale == "id":
        if medium == "reply":
            for m in re.finditer(r"(?i)\b(?:Dengan demikian|Pada dasarnya|Kesimpulannya)\b", prose_clean):
                findings.append(
                    Finding(
                        tier=2,
                        rule_id="T2_ID_BAKU_REPLY",
                        severity="warning",
                        line=_line_of(newlines, m.start()),
                        match=m.group(0),
                        message="Rigid Bahasa Baku connector in conversational Indonesian reply.",
                        suggestion="Use direct conversational Indonesian wording.",
                    )
                )
        _check_em_dash_density(
            prose_clean, newlines, 3, findings, "High em-dash density (>= 3) in Indonesian prose."
        )

    elif locale == "vi":
        _check_em_dash_density(
            prose_clean, newlines, 3, findings, "High em-dash density (>= 3) in Vietnamese prose."
        )

    return findings


def _iter_paragraphs(prose_masked: str) -> Iterable[tuple[int, str]]:
    """Yield (start_offset, paragraph_text) for blank-line-separated paragraphs."""
    pos = 0
    for block in re.split(r"(\n[ \t]*\n)", prose_masked):
        if block.strip() == "":
            pos += len(block)
            continue
        cleaned = block.replace(MASK_CHAR, " ").strip()
        if cleaned and not re.match(r"^#{1,6}\s+", cleaned):
            yield pos, cleaned
        pos += len(block)


def _check_tier3(
    prose_masked: str, locale: str, newlines: list[int]
) -> tuple[list[Finding], list[SubthresholdSignal]]:
    spec = TIER3_SPECS.get(locale, TIER3_SPECS["en"])
    findings: list[Finding] = []
    subthreshold: list[SubthresholdSignal] = []

    for offset, paragraph in _iter_paragraphs(prose_masked):
        line_no = _line_of(newlines, offset)
        families: list[str] = []
        matched_examples: list[str] = []

        for family_name, patterns in (
            ("negative_contrast", spec.negative_contrast),
            ("meta_preview_or_closer", spec.meta_preview_or_closer),
            ("calque_or_vague_attr", spec.calque_or_vague_attr),
        ):
            for pat in patterns:
                m = re.search(pat, paragraph)
                if m:
                    families.append(family_name)
                    matched_examples.append(m.group(0).strip())
                    break

        lexa_hits: list[str] = []
        for pat in spec.lexa_terms:
            m = re.search(pat, paragraph)
            if m:
                lexa_hits.append(m.group(0).strip())

        if len(lexa_hits) >= 2:
            families.append("lexa_cluster")

        if len(families) >= 2 or len(lexa_hits) >= 3:
            severity = "error" if len(families) >= 3 else "warning"
            examples = matched_examples + lexa_hits
            findings.append(
                Finding(
                    tier=3,
                    rule_id="T3_SLOP_CLUSTER",
                    severity=severity,
                    line=line_no,
                    match=", ".join(examples[:4]),
                    message=(
                        f"Co-occurring {locale} slop cluster "
                        f"(families={','.join(families) or 'lexa_density'}, lexa_hits={len(lexa_hits)})."
                    ),
                    suggestion="Rewrite paragraph directly without contrast templates, meta-previews, or filler connectors.",
                )
            )
        elif families or lexa_hits:
            subthreshold.append(
                SubthresholdSignal(line=line_no, families=families, lexa_hits=lexa_hits)
            )

    return findings, subthreshold


def lint_text(
    text: str,
    *,
    lang: str = "auto",
    medium: str = "general",
    expected_lang: str | None = None,
    diff_chars: int | None = None,
    strip_quotes: bool | None = None,
) -> dict[str, object]:
    """Lint text and return compact structured dictionary."""
    if medium not in SUPPORTED_MEDIA:
        raise ValueError(f"Unsupported medium: {medium}")

    canonical_lang: str | None
    if lang.strip().lower() == "auto":
        canonical_lang = None
    else:
        canonical_lang = normalize_locale(lang)
        if canonical_lang is None:
            raise ValueError(f"Unsupported locale: {lang}")

    canonical_expected: str | None = None
    if expected_lang is not None:
        canonical_expected = normalize_locale(expected_lang)
        if canonical_expected is None:
            raise ValueError(f"Unsupported expected locale: {expected_lang}")

    use_strip_quotes = (medium == "pr") if strip_quotes is None else strip_quotes
    prose_masked, trailer_masked = mask_markdown(text, strip_quotes=use_strip_quotes)
    detected_locale, confidence = detect_locale(prose_masked)
    active_locale = canonical_lang or detected_locale
    if canonical_lang is not None and active_locale != detected_locale and confidence != "low":
        eval_locale = active_locale
    else:
        eval_locale = active_locale

    # When validating expected_lang, check the detected language of the text.
    newlines = [i for i, ch in enumerate(text) if ch == "\n"]

    t1 = _check_tier1(
        prose_masked=prose_masked,
        trailer_masked=trailer_masked,
        locale=eval_locale,
        detected_locale=detected_locale,
        expected_locale=canonical_expected,
        locale_confidence=confidence,
        medium=medium,
        diff_chars=diff_chars,
        newlines=newlines,
    )
    t2 = _check_tier2(prose_masked, eval_locale, medium, newlines)
    t3, subthreshold = _check_tier3(prose_masked, eval_locale, newlines)

    findings = sorted([*t1, *t2, *t3], key=lambda f: (f.tier, f.line, f.rule_id))
    errors = sum(1 for f in findings if f.severity == "error")
    warnings = sum(1 for f in findings if f.severity == "warning")
    info = sum(1 for f in findings if f.severity == "info")

    return {
        "ok": errors == 0,
        "locale": eval_locale,
        "detected_locale": detected_locale,
        "locale_confidence": confidence,
        "medium": medium,
        "counts": {"errors": errors, "warnings": warnings, "info": info},
        "findings": [f.to_dict() for f in findings],
        "subthreshold_signals": [s.to_dict() for s in subthreshold],
    }


def format_text_report(report: dict[str, object]) -> str:
    counts = report["counts"]
    assert isinstance(counts, dict)
    lines = [
        f"locale={report['locale']} (detected={report['detected_locale']}, confidence={report['locale_confidence']}) "
        f"medium={report['medium']} ok={report['ok']} errors={counts['errors']} warnings={counts['warnings']}"
    ]
    for f in report["findings"]:  # type: ignore[union-attr]
        assert isinstance(f, dict)
        sugg = f" -> {f['suggestion']}" if f.get("suggestion") else ""
        lines.append(
            f"[T{f['tier']}][{f['severity']}][line {f['line']}] {f['rule_id']}: {f['message']} ({f['match']}){sugg}"
        )
    sub = report.get("subthreshold_signals", [])
    if sub:
        lines.append(f"subthreshold_signals={len(sub)} (co-occurrence below Tier 3 threshold; not flagged)")
    return "\n".join(lines)


def _read_input(path_arg: str) -> str:
    if path_arg == "-":
        return sys.stdin.read()
    path = Path(path_arg)
    if not path.is_file():
        raise FileNotFoundError(f"Input file not found: {path_arg}")
    return path.read_text(encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Deterministic multilingual AI-slop and orthotypography linter."
    )
    parser.add_argument("path", nargs="?", default="-", help="Markdown/text file path or '-' for stdin.")
    parser.add_argument("--lang", default="auto", help="Target locale ('auto' or supported BCP-47 tag).")
    parser.add_argument("--medium", default="general", choices=SUPPORTED_MEDIA, help="Text medium profile.")
    parser.add_argument("--expected-lang", default=None, help="Expected language to catch unwanted overrides.")
    parser.add_argument("--diff-chars", type=int, default=None, help="Diff character count for PR bloat check.")
    parser.add_argument(
        "--strip-quotes",
        action="store_true",
        default=None,
        help="Strip '>' blockquotes and <details> blocks (auto-enabled in --medium pr).",
    )
    parser.add_argument("--format", default="json", choices=("json", "text"), help="Output format.")
    parser.add_argument("--strict", action="store_true", help="Exit 1 on warnings as well as errors.")
    parser.add_argument("--list-locales", action="store_true", help="Print supported locales as JSON and exit.")

    args = parser.parse_args(argv)
    if args.list_locales:
        print(json.dumps(list(SUPPORTED_LOCALES), ensure_ascii=False, separators=(",", ":")))
        return 0

    if args.diff_chars is not None and args.diff_chars < 0:
        print("error: --diff-chars must be non-negative", file=sys.stderr)
        return 2

    if args.lang.strip().lower() != "auto" and normalize_locale(args.lang) is None:
        print(f"error: unsupported locale: {args.lang}", file=sys.stderr)
        return 2

    if args.expected_lang is not None and normalize_locale(args.expected_lang) is None:
        print(f"error: unsupported expected locale: {args.expected_lang}", file=sys.stderr)
        return 2

    try:
        text = _read_input(args.path)
        report = lint_text(
            text,
            lang=args.lang,
            medium=args.medium,
            expected_lang=args.expected_lang,
            diff_chars=args.diff_chars,
            strip_quotes=args.strip_quotes,
        )
    except (FileNotFoundError, ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, separators=(",", ":")))
    else:
        print(format_text_report(report))

    counts = report["counts"]
    assert isinstance(counts, dict)
    if counts["errors"] > 0:
        return 1
    if args.strict and counts["warnings"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
