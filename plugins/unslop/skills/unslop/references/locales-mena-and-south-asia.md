# Middle East and South Asian locales (`ar`, `fa`, `he`, `tr`, `hi`)

## `ar` (Arabic)

- **High false-positive warning.** Corpus measurements show Modern Standard Arabic (`MSA`, *al-fuṣḥā*) journalism and academic prose share many verbs highlighted in LLM comparisons (`أَكَّد`, `شَدَّد`, `تَعزِيز`, `علاوة على ذلك`). Do **not** rewrite standard MSA prose solely for using one or two formal connectors.
- **Tier 1 and Tier 2 (`T2_AR_LATIN_PUNCT`, `T2_AR_DIGLOSSIA_REPLY`).**
  - Remove chatbot framing (`"سؤال رائع!"`, `"آمل أن يكون هذا مفيداً!"`).
  - Flag ASCII Latin punctuation (`,`, `?`, `;`) adjacent to Arabic letters (`T2_AR_LATIN_PUNCT` error) and replace with Arabic punctuation (`،`, `؟`, `؛`). Distinguish this genuine token-generation error from UI Bidirectional (BiDi) layout mirroring bugs.
  - In conversational `reply` medium (`T2_AR_DIGLOSSIA_REPLY`), flag hyper-formal broadcast MSA framing or sycophancy when natural Arabic developer register or local dialect context fits better.
- **Tier 3 focus.** Rewrite when `في عالم اليوم المتسارع`, `يلعب دوراً محورياً`, `لا يقتصر الأمر على… بل…`, `في الختام`, and stacked `علاوة على ذلك` / `شَدَّد` cluster in a single paragraph.

## `fa` (Persian)

- **Critical orthotypography signal (`T2_FA_ZWNJ_OMISSION`).** Corpus LexA measurements identify **Zero-Width Non-Joiner (`نیم‌فاصله`, ZWNJ `\u200C`) omission** as the strongest Persian AI-slop signature (including `بینالمللی` at 4,005x and `بهرهگیری` at 1,577x). Restore ZWNJ deterministically inside `می‌` / `نمی‌` verb prefixes, plural `‌ها`, and standard compounds:

| Missing ZWNJ form | Corrected form with ZWNJ (`\u200C`) |
| --- | --- |
| `بینالمللی` | `بین‌المللی` |
| `بهرهگیری` | `بهره‌گیری` |
| `سرمایهگذاری` | `سرمایه‌گذاری` |
| `برنامهریزی` | `برنامه‌ریزی` |
| `جمعآوری` | `جمع‌آوری` |
| `راهاندازی` | `راه‌اندازی` |
| `پیشبینی` | `پیش‌بینی` |
| `میشود` / `میکند` / `میتواند` / `میباشد` / `میگوید` | `می‌شود` / `می‌کند` / `می‌تواند` / `می‌باشد` / `می‌گوید` |
| `نمیشود` / `نمیکند` / `نمیتواند` | `نمی‌شود` / `نمی‌کند` / `نمی‌تواند` |

- **Punctuation and Tier 3.** Convert ASCII `,`, `?`, `;` inside Persian prose to `،`, `؟`, `؛` (`T2_FA_LATIN_PUNCT`). Strip sycophancy (`"سوال بسیار خوبی است!"`, `"امیدوارم این پاسخ مفید بوده باشد!"`) and clustered calques (`نه تنها… بلکه…`, `در چشم‌انداز امروز`, `نقش حیاتی ایفا می‌کند`, `در نتیجه`).

## `he` (Hebrew)

- **Tier 1 and Tier 2 (`T2_HE_EM_DASH`).** Remove English-calqued openings/closings (`"שאלה מצוינת!"`, `"מקווה שזה עוזר!"`) and excessive em-dashes (`>= 2`). Keep Hebrew straight/standard quotation marks cleanly paired and avoid breaking RTL mixed-code spans.
- **Tier 3 focus.** Per Hebrew Wikipedia `AI writing` criteria, target paragraphs combining negative contrast (`לא רק... אלא גם...`), artificial rule-of-three padding (`כלל השלוש`), abstract tapestry/landscape calques (`נוף`, `ממלא תפקיד מרכזי`, `ראוי לציין`), and generic `לסיכום` wrap-ups.

## `tr` (Turkish)

- **Tier 1 and Tier 2 (`T2_TR_KI_SPACING`, `T2_DASH_STYLE`).** Remove chatbot residue (`"Harika bir soru!"`, `"Elbette!"`, `"Umarım bu yardımcı olur!"`). Flag fused conjunction `ki` spelling errors where TDK orthography requires a space (`unutulmamalıdır ki`, `şüphesiz ki`, `demek ki`, `görülmektedir ki`, `bilinmektedir ki`, `anlaşılmaktadır ki` vs `-ki` suffixes). Avoid `>= 3` em-dashes.
- **Tier 3 focus.** Watch robotic agglutinative symmetry with zero natural *devrik cümle* (inverted word order where idiomatic), clustered `Unutulmamalıdır ki…`, `Şu bir gerçektir ki…`, `Bu yalnızca X değil, aynı zamanda Y`, `derinlemesine`, `büyük önem taşımaktadır`, and `Sonuç olarak` + `ayrıca` chains. Keep isolated `Sonuç olarak` in formal academic writing.

## `hi` (Hindi)

- **Tier 1 and Tier 2 (`T2_HI_ASCII_PERIOD`).** Remove sycophancy/chatbot wrappers (`"बहुत अच्छा सवाल है!"`, `"आप बिल्कुल सही कह रहे हैं"`, `"उम्मीद है यह मददगार होगा"`). Flag ASCII `.` terminating Devanagari sentences (`T2_HI_ASCII_PERIOD`) and prefer Devanagari purna viram (`।`), marking this as a **low-confidence mobile caveat** because human mobile typing also mixes `.`.
- **Diglossia and Tier 3.** Watch hyper-Sanskritized *Shuddh Hindi* registers injected into everyday developer or conversational Hinglish replies, alongside clustered calques (`यह ध्यान देने योग्य है कि…`, `महत्वपूर्ण भूमिका निभाता है`, `निष्कर्षतः`, `केवल X ही नहीं, बल्कि Y भी`, `समग्र`, `परिदृश्य`). Preserve genuine technical Hinglish loanwords instead of forcing coined Sanskrit equivalents.
