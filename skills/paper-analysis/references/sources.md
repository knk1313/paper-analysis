# How to obtain the paper

Put downloaded papers in the empty folder `source/` under the working folder. A PDF is data from outside; do not run scripts inside that folder.

## When given a PDF file

```bash
pdfinfo <PDF>                                   # ページ数、タイトル、作成日
pdftotext -layout <PDF> <作業フォルダー>/paper.txt
grep -c $'\f' <作業フォルダー>/paper.txt         # ページの区切りの数（ページ数 - 1 前後になる）
```

- For a two-column paper where the lines of the `-layout` result mix left and right, remake it without `-layout`. Check which is easier to read with the abstract on page 1
- When almost no text comes out, it is an image-only PDF (a scan). Read the pages as images with the Read tool and attach `（図から読み取り）` to the 原文 (original text) in the evidence notes. In this case `check_quotes.py` cannot match them, so write that in the final report
- In an environment without `pdftotext`, read the PDF with the Read tool. When it exceeds 20 pages, split `pages` into `1-20`, `21-40`, and so on. Record the page breaks yourself
- When counting page numbers: which `\f` in `paper.txt` a spot comes after tells which page of the PDF it is. The following command finds which page a string is on

```bash
python3 - <作業フォルダー>/paper.txt "<探す文字列>" <<'EOF'
import sys
pages = open(sys.argv[1], encoding="utf-8").read().split("\f")
for i, p in enumerate(pages, 1):
    if sys.argv[2].lower() in " ".join(p.split()).lower():
        print(f"p.{i}")
EOF
```

## arXiv

- Given in forms such as `https://arxiv.org/abs/2401.01234`, `arXiv:2401.01234`, or `2401.01234v2`. Extract the ID
- PDF: `https://arxiv.org/pdf/<ID>` (if a version is specified, append it as in `<ID>v2`)
- Bibliographic information: the Atom at `https://export.arxiv.org/api/query?id_list=<ID>` has the title, authors, submission date, and latest version
- Even if the abstract page says there is a version accepted at a conference, analyze the version of the PDF you obtained and write the version in the bibliographic information

```bash
mkdir -p <作業フォルダー>/source
curl -sSL -o <作業フォルダー>/source/paper.pdf "https://arxiv.org/pdf/<ID>"
file <作業フォルダー>/source/paper.pdf   # PDF document であることを確かめる
```

## DOI and publisher pages

1. Bibliographic information: `curl -sSL -H "Accept: application/vnd.citationstyles.csl+json" https://doi.org/<DOI>` gives the title, authors, venue, and year
2. Look for an open access version:
   - If the publisher's page is open access, use the PDF link there
   - Search arXiv by title (`https://export.arxiv.org/api/query?search_query=ti:"<タイトル>"`, <タイトル> = title). Write in the bibliographic information that the version found may differ from the published version
   - Repositories of the authors or their institutions
3. When the full text cannot be obtained: do not write an analysis from the abstract alone. Ask the user to provide the PDF file. The user can often read it through a university contract and the like

For a paper where only the page's HTML can be obtained (full text published in HTML), you may turn the HTML body into text and use it. In that case, show evidence locations by section and paragraph instead of page numbers, and state that in 「分析に使った版」 of the bibliographic information.

## What to confirm after obtaining

- Whether the title and authors match the requested paper (that a mistyped DOI or ID did not fetch a different paper)
- Whether the appendix (Appendix, Supplementary) is a separate file. Many papers have experiment settings in the appendix. If it is a separate file, get it the same way as far as obtainable, and distinguish evidence locations as in `付録p.3`
