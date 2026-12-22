# Proofreading the Japanese (with a budget cap)

Proofread the manuscript's Japanese with the rules of the docs-rules skill (https://github.com/knk1313/docs-rules). Following the docs-rules procedure as is uses tens of thousands of tokens on reading rule sections and repeating rewrites. In paper analysis, proofreading is a finishing step, so divide it into the following stages and do only the range that does not exceed the caps.

## Caps

| Item | Default | How to change |
| --- | --- | --- |
| Number of violations passed to rewriting | 30 | `proof.py --max <件数>` (<件数> = count) |
| Number of rewrites | Once | Only when the user asked for 「校正を繰り返して」, up to 3 times |
| Finishing with docs-rules inspection (stage 3) | Not done | Only when the user asked for 「しっかり校正して」 |

When the user said 「校正はいらない」「急いで」, skip proofreading and write that in the report.

## Stage 1: mechanical scoring (done by default)

```bash
python3 <スキルのディレクトリ>/scripts/proof.py <作業フォルダー>/report.md --save <作業フォルダー>/score-1.json
```

- `proof.py` finds and runs docs-rules' `evaluators/score.mjs` and outputs only up to 30 violations, one per line. The whole scoring result (long parts such as the rule list) is written only to the `--save` file and not output to the conversation
- Findings on quoted original text (`原文：` lines and `>` lines) and on evidence locations (`〔…〕`) are excluded because they must not be fixed
- Exit code 3 means docs-rules or Node.js is missing. Skip proofreading and write 「docs-rulesが見つからないため校正を省いた」 in the report
- When the location of `score.mjs` is not found, it can be passed with `--score <パス>` (<パス> = path) or the environment variable `DOCS_RULES_SCORE`

## Stage 2: rewriting (once by default)

Fix only the violations reported in stage 1.

- If there is a suggested fix after `→` (`「A」→「B」`), follow it
- Only for violations you do not know how to fix, search docs-rules' `rules/` for the section of the rule ID and read it (`grep -n -A 12 "<ルールID>" <docs-rulesのディレクトリ>/rules/*.md`, with the rule ID and the docs-rules directory). Do not read whole rule files, because that is the main cause of token use
- Do not change factual content (numbers, proper nouns, evidence locations, quoted original text). Do not fix violations whose fix would change the meaning; report them as remaining violations
- After rewriting, run `proof.py` again and save with `--save <作業フォルダー>/score-2.json`. Use the change in the number of violations in the report

After rewriting, always rerun `check_quotes.py`.

## Stage 3: finishing with docs-rules inspection (only when asked)

After stage 2, fix the remaining violations with no cap on their number, by the 「検査して直す」 (inspect and fix) procedure of the docs-rules skill. Do not do AI evaluation. `lookup.mjs` and `diff.mjs` are in the same `evaluators/` as the `score.mjs` that `proof.py` prints on its first line.

1. Copy the `report.md` before fixing to `<作業フォルダー>/report-before-3.md`
2. Output all violations with `python3 <スキルのディレクトリ>/scripts/proof.py <作業フォルダー>/report.md --max 1000 --save <作業フォルダー>/score-3.json`. Findings on quotes and evidence locations are excluded as in stage 1. `score-3.json` also contains the excluded findings, so fix only the violations `proof.py` output
3. Read only the sections of the violated rules with `node <evaluatorsのディレクトリ>/lookup.mjs --violations <作業フォルダー>/score-3.json`
4. Fix first those violations in `score-3.json` whose `severity` is 「誤り」. For violations whose `confidence` is 「中」, read the place and fix only when it really is a violation
5. Run `proof.py` again with `--max 1000`. Repeat until there are no violations or the same violation remains two times in a row, with up to 3 repetitions
6. Confirm with `node <evaluatorsのディレクトリ>/diff.mjs <作業フォルダー>/report-before-3.md <作業フォルダー>/report.md` that numbers, dates, negations, degrees of certainty (「必ず」「おそらく」 and the like), and words in Latin letters or URLs have not changed. If they have, revert to the form before fixing

After stage 3 too, rerun `check_quotes.py`.

## How to write the report

```text
校正：機械の採点で違反18件 → 書き直し1回で残り2件（NOT-016「ヶ」は固有名詞のため残した、ほか1件）
```

When stage 3 was done, also write the number of repetitions and the places reverted because of the meaning diff.
