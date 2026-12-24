---
name: paper-analysis
description: 論文1本を、本文に書かれた事実だけを根拠に深く読み解き、日本語のレポート（HTMLのArtifact）にまとめる。PDFのファイル、arXivのURLやID、DOI、論文のページのURLを渡されて「この論文を分析して」「論文を読み解いて」「論文を要約して」「この論文は何をしたのか知りたい」「輪読の前に中身を押さえたい」と頼まれたときに使う。英語の論文を日本語で理解したいとき、手法や実験の結果を正確に押さえたいとき、論文の名前や「この論文」とだけ言われたときにも、論文1本の中身を理解する依頼であれば使う。
---

# paper-analysis

Make a report for deeply understanding one paper. The value of the report is in showing 「論文に何が書いてあるか」 (what the paper says) accurately, with the location of the evidence. The reader expects to use the report as an entry point back to the original, so do not write what is not in the paper (the analyst's impressions, implications for the user's research, evaluation based on knowledge outside the paper).

Write the report and the final reply in Japanese.

## Overall flow

1. Obtain the paper and turn the body into text
2. Make evidence notes (extract facts from the paper with location and original text)
3. Write the report manuscript (Markdown) using only the evidence notes as material
4. Check the manuscript (matching of quoted original text, matching of numbers)
5. Proofread the Japanese (with a budget cap)
6. Turn it into HTML and publish as an Artifact

Keep working files together: create `paper-analysis-<短い名前>/` (<短い名前> = a short name) in the working location (inside the scratchpad if there is one). Put downloaded papers in an empty folder called `source/` under it.

## 1. Obtain the paper

The procedure for each kind of input is in `references/sources.md`. Only the key points are written here.

- PDF file: turn it into text with `pdftotext -layout <PDF> <作業フォルダー>/paper.txt` (<作業フォルダー> = the working folder). Without `pdftotext`, read it with the Read tool by specifying pages (up to 20 pages at a time)
- arXiv: get the PDF from `https://arxiv.org/pdf/<ID>`. If a version (v1, v2…) is specified, follow it; otherwise use the latest version, and write the version used in the report
- DOI or publisher URL: first look for an open access version. When the full text cannot be obtained, do not analyze from the abstract alone; ask the user for the PDF. The abstract alone cannot achieve the purpose of 「深い理解」

After turning it into text, confirm that the page breaks (`\f`) remain, because page numbers are used as evidence.

## 2. Make evidence notes

Read the body from beginning to end and extract the following items into `<作業フォルダー>/evidence.md`. Write the report using only these notes as material. Writing the report directly while reading makes it easy for things filled in from memory and knowledge outside the paper to get mixed in.

- What the authors give as the research question, purpose, and contributions
- Method, data, experiment settings (numbers, conditions, comparison targets)
- Results (numbers in tables and figures. Do not drop units or conditions)
- Interpretations, limitations, and future work stated by the authors
- Definitions of terms (those defined in the paper)

Write each item in the following form.

```text
- [p.5 §3.2] 提案手法は、検証データで正解率91.2%を達成した
  原文："Our method achieves 91.2% accuracy on the validation set"
```

- Show the location by page (`p.`), section (`§`), and figure or table (`図2`, `表3`). For the page number, use which page of the PDF it is, not the number printed in the paper (because some papers print none). If you used printed page numbers, state that in the report's bibliographic information
- Copy the original text verbatim from the paper. It is matched mechanically later, so do not paraphrase or abbreviate. When it is long, copy only the one sentence central to the claim
- Pick up information that does not become text, such as numbers inside figures, by viewing the page as an image with the Read tool. In that case write `（図から読み取り）` on the 原文 (original text) line

## 3. Write the manuscript

Write the Japanese manuscript to `<作業フォルダー>/report.md` with the structure of `references/report-template.md`.

### What to write and what not to write

| Write | Do not write |
| --- | --- |
| Facts, numbers, and claims written in the paper | The analyst's evaluation (「画期的」「説得力がある」 and the like) |
| Limitations and open issues the authors themselves stated | Pointing out weaknesses the paper does not state |
| Explanations of terms based on definitions in the paper | Implications for the user's research or proposals for application |
| Explicit statement of what is not written in the paper (「データの規模は記載がない」) | Supplements or guesses from knowledge outside the paper |

The last row is important. When an explanation from outside the paper (the meaning of a general term and the like) is truly needed for understanding, write it only inside or right after the glossary, and mark it explicitly with `論文外の補足：` (for how to write it, see the example in `references/report-template.md`). Do not mix it into the body sections.

### How to show evidence

- At the end of each sentence stating a fact, attach the location of the evidence in the form `〔p.5 §3.2〕`. When there are several, write `〔p.5 §3.2、表3〕`
- At places central to a claim, add the original text from the evidence notes as a quote (`> 原文："..."`). Attaching it to every sentence makes it hard to read, so narrow it to 2 to 4 places per section
- Distinguish the authors' claims (「〜と著者は述べている」) from results shown by experiments (「表3では〜」), so the reader can judge how far things are backed by evidence

### Prose

- Assume a reader who knows the field to some extent but has not yet read this paper
- Write English technical terms as `訳語（原語）` (translated term (original)) at first appearance. If there is no established translation, write the original as is
- Write numbers as in the original and do not round. Always attach units and conditions (on which data, compared with what)

## 4. Check the manuscript

### Matching the original text (mechanical)

```bash
python3 <スキルのディレクトリ>/scripts/check_quotes.py <作業フォルダー>/report.md <作業フォルダー>/paper.txt
```

`<スキルのディレクトリ>` (the skill directory) is the absolute path of the directory containing this SKILL.md. If a `原文："..."` in the manuscript is not found in the body, it is reported with the line number. A quote whose quotation marks are missing or not closed cannot be matched, and is also reported. A quote that is not found is either a copying mistake or a sentence that is not in the paper. Search `paper.txt` and fix it to the correct sentence, or delete the quote. Lines with `（図から読み取り）` are excluded from matching.

### Matching numbers and claims (check by reading)

Compare the numbers in the manuscript one by one with the body at the evidence location. The following mix-ups are especially likely.

- Table rows and columns (which method's and which dataset's value it is)
- Direction of comparison (the baseline of 「〜より高い」「〜%改善」)
- Confusing the authors' claims with results (whether something the authors wrote as 「示唆される」 is written as 「示した」)

If during matching you notice disagreements between statements within the paper (numbers in the abstract or body differ from numbers in a table, and so on), write them in the 「論文の中の食い違い」 section of the manuscript with both locations. It is a comparison between facts within the paper, so it is not evaluation.

Where you fix something, fix the evidence notes too.

## 5. Proofread the Japanese

Proofread the manuscript with the rules of the docs-rules skill. Loading all the docs-rules rules uses tens of thousands of tokens, so here set a budget cap. The procedure and how to change the caps are in `references/proofreading.md`. The default caps are as follows.

| Item | Default |
| --- | --- |
| Mechanical scoring (`score.mjs`) | Once. Uses almost no LLM tokens |
| Violations passed to rewriting | Up to 30 |
| Number of rewrites | Once |
| Finishing with docs-rules inspection (no cap on the number of violations; also uses `lookup.mjs` and `diff.mjs`) | Not done. Only when the user asked for 「しっかり校正して」 |

In an environment without docs-rules, skip proofreading and write that in the final report.

In proofreading, do not change the factual content. Fix only the wording, and do not touch numbers, evidence locations, or the contents of `原文："..."`. After proofreading, run `check_quotes.py` once more and confirm that the quotes are not broken.

## 6. Turn it into HTML and publish

```bash
node <スキルのディレクトリ>/scripts/render.mjs <作業フォルダー>/report.md <出力先>.html --theme dads \
  --footer "〔 〕は根拠の場所（PDFのページ、節、図表）を示します。このレポートは、論文に書かれた内容だけを根拠にまとめたものです。正確な内容は原文で確かめてください。"
```

Runs on Node.js 18 or later. No npm packages need to be installed. If Node.js is missing and it cannot run, do not write HTML by hand; write that fact and the path of `report.md` in the final report.

It makes HTML that follows the tokens of the Digital Agency Design System (デジタル庁デザインシステム, DADS) as a single file with no external files. It supports both light and dark, and arranges the table of contents, highlighting of evidence locations, and display of quotes. The origin of the design and how to change it are in `references/design.md`.

- Environment with the Artifact tool: publish the HTML as an Artifact and show the user the link. Set `icon` to `book`
- Apps such as claude.ai: display the HTML as an Artifact. If it cannot be displayed, pass the HTML file in a form the user can download
- Environment with neither: show the path of the HTML file

Do not rewrite the HTML by hand. To change something, edit `report.md` and rebuild, so the contents of the manuscript and the HTML do not diverge.

## Final report

In chat, do not repeat the contents of the report; write only the following, briefly.

```text
分析レポート：<ArtifactのリンクかHTMLのパス>
対象：<著者>（<年>）"<タイトル>"（<arXiv ID、DOIなど>）
点検：引用の照合 12件すべて一致、数値の照合 済み
校正：機械の採点で違反18件 → 書き直し1回で残り2件
```

If there were circumstances that narrowed the scope of the analysis, such as the full text being unobtainable or a figure being unreadable, write them here.
