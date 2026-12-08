# European locales (`en`, `de`, `de-CH`, `fr`, `es`, `pt-BR`, `pt-PT`, `it`, `ru`, `pl`, `nl`, `sv`)

## `en` (English)

- **Tier 2 (`docs`, `pr`, `commit`).** Use straight ASCII quotes (`T2_EN_CURLY_QUOTES`), keep em-dash (`—`) count below 3 (`T2_EM_DASH_DENSITY`), prefer sentence-case headings, and drop `-ing` participle padding ("highlighting...", "ensuring...").
- **Tier 3 focus.** Watch generational drift: older models spike `delve`, `underscore`, `intricate`, `testament`, `vibrant`; newer models shift toward `additionally`, `emphasize`, `revolutionize`, `prespecified`, `materially`, `not just X, but Y`, `from X to Y`, and abstract metaphor nouns (`substrate`, `wedge`, `harness`, `scaffolding`, `flywheel`). Require cluster co-occurrence before rewriting formal prose (protecting non-native speakers).

## `de` and `de-CH` (German and Swiss German)

- **Tier 2 (`T2_DE_UNSPACED_EM_DASH`, `T2_DE_TV_MIX`, `T2_DECH_ESZETT`).** Standard German prose uses spaced en-dash (` – `), never unspaced American em-dash (`word—word`). Replace unspaced `—` with ` – ` or commas/periods. Maintain consistent address (`Sie` vs `du`/`ihr`) within the same piece (`T2_DE_TV_MIX`). Under `de-CH`, flag `ß` (`T2_DECH_ESZETT`) and convert to `ss`.
- **Tier 3 focus.** Watch translated tapestry/dive calques (`eintauchen`, `reicher kultureller Teppich`, `vielschichtig`, `zusammenfassend`), LexA spikes (`betonen`, `hervorheben`, `darüber hinaus`, `dabei`), meta-previews (`In diesem Artikel sehen wir uns...`), and `nicht nur…, sondern…`. Keep human newspaper Feuilleton prose untouched on isolated formal adjectives like `entscheidend`.

## `fr` (French)

- **Tier 2 (`T2_FR_DOUBLE_PUNCT_SPACE`, `T2_FR_APOSTROPHE_MIX`, `T2_FR_TITLE_CASE_HEADING`).** French punctuation requires a space (ideally narrow NBSP, plain space acceptable in Markdown) before `;`, `:`, `!`, `?` when trailing French letters (`Bonjour !` not `Bonjour!`), while ignoring URLs and timestamps. Pick one apostrophe style consistently (`'` vs `’`) instead of mixing both. Avoid English Title Case on French headings ("Nouvelle Fonctionnalité Pour Le Cache" -> "Nouvelle fonctionnalité pour le cache"); keep guillemets `« texte »` when French typographic quotes are intended.
- **Tier 3 focus.** Rewrite clustered `plonger dans`, `tapisserie`, `paysage`, `captiver`, `faire du sens` (anglicism -> `avoir du sens`), `En somme`, `Dans cet article, nous...`, and `ne [V] pas..., mais...`.
- **False-positive guard.** French *dissertation* training expects structured connectors like `En somme`; flag them only outside formal essays or when paired with anglicisms and negative contrast clusters.

## `es` (Spanish)

- **Tier 2 (`T2_ES_CAPITALIZATION`, `T2_EM_DASH_DENSITY`).** Per RAE rules, keep months (`enero`, `diciembre`), weekdays (`lunes`), and non-initial heading words lowercase (`Configuración del servidor`, not `Configuración Del Servidor`). Cut `>= 3` em-dashes in prose.
- **Tier 3 focus.** Flag clustered `Cabe destacar que…`, `En el panorama actual`, `además`, `sumergirse`, `un tapiz de`, `No solo…, sino también…`, and excessive `gerundio de posterioridad` ("lanzó la actualización, mejorando así..."). Watch unintended flattening into generic *español neutro* when the target project clearly writes in Spain (`vosotros`) or Rioplatense (`vos`).

## `pt-BR` and `pt-PT` (Portuguese varieties)

- **Critical variety policy (`T2_PT_VARIETY_DRIFT`).** Never classify Brazilian or European Portuguese regional features as AI slop by themselves. Check **only** for unintended drift against the explicitly selected locale (`pt-BR` vs `pt-PT`):
  - Under `--lang pt-PT`, warn on Brazilian forms: `você` (where European `o senhor`/`tu`/omitted subject belongs), progressive `estou/está/estão <verbo>ndo` (prefer `estou a fazer`), and Brazilian vocabulary (`tela` -> `ecrã`, `celular` -> `telemóvel`, `arquivo` -> `ficheiro`, `usuário` -> `utilizador`, `ônibus` -> `autocarro`, `aplicativo` -> `aplicação`, `baixar` -> `transferir`/`descarregar`).
  - Under `--lang pt-BR`, warn on accidental European terms: `ecrã`, `telemóvel`, `ficheiro`, `utilizador`, `autocarro`.
- **Tier 3 focus.** Trim `"Ótima pergunta!"`, `"Vale ressaltar que…"`, `"Em resumo"`, `"mergulhar"`, `"No atual cenário…"`, `"papel fundamental"`, and chained `Além disso`.

## `it` (Italian)

- **Tier 2 (`T2_DASH_STYLE`, `T2_TITLE_CASE_HEADING`).** Replace unspaced `—` or `>= 3` em-dashes with commas, periods, or spaced ` – `, and use sentence case for Italian headings.
- **Tier 3 focus.** Flag clustered `"Ottima domanda!"`, `Immergersi`, `un ricco arazzo di…`, `nel panorama attuale`, `inoltre`, `tuttavia`, `cruciale`, and `non solo…, ma anche…`. Respect standard Italian academic closers (`In conclusione`) unless clustered.

## `ru` (Russian)

- **Tier 2 (`T2_RU_TYPOGRAPHY`).** Keep Russian em-dashes spaced (` — `), avoid excessive counts (`>= 4`), and avoid mixing `«ёлочки»` and straight `""` quotes in prose.
- **Tier 3 focus.** Remove Wikipedia-cataloged `ВП:Конечно` chatbot strings (`"Я надеюсь, это помогло Вам"`, `"Вы абсолютно правы!"`), `ВП:ИИТАВТ` forced synonym cycling (`данный/указанный/рассматриваемый`), `погрузиться`, `Стоит отметить`, `играет ключевую роль`, `Не только… но и…`, and bureaucratic *канцелярит* stacked onto English PR prose.

## `pl`, `nl`, `sv` (Polish, Dutch, Swedish)

- **`pl` (Polish).** Prefer spaced ` – ` over unspaced `—` and sentence-case headings. Trim `"Świetne pytanie!"`, `"Masz absolutną rację!"`, `zanurzmy się`, `krajobraz technologiczny`, `kluczowy`, `Warto zauważyć`, anglicism `na końcu dnia`, and symmetric hedging `Z jednej strony… z drugiej jednak strony…`. Keep single *rozprawka* essay signposts like `Podsumowując` intact unless clustered.
- **`nl` (Dutch).** Cut English-to-Dutch LinkedIn calques (`Diepe duik`, `Van cruciaal belang`, clustered `daarnaast`/`benadrukken`) and unspaced `—` (`T2_DASH_STYLE`). Restore crisp Dutch directness (`Directe taal`) instead of hedging spirals.
- **`sv` (Swedish).** Cut `"Bra fråga!"`, `Dyka ner i`, `avgörande`, `landskap`, and heavy bureaucratic *kanslisvenska* nominal compounds paired with English metaphors. Use spaced ` – ` and sentence-case headings.
