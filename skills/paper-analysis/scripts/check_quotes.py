#!/usr/bin/env python3
"""レポートの `原文："..."` が、論文の本文に一字一句あるかを確かめる。

使い方:
    python3 check_quotes.py <report.md または evidence.md> <paper.txt>

- PDF からテキストにしたときの揺れ（改行、行末のハイフン、合字、引用符の形、空白）は吸収して比べる
- 引用は、行の途中や表の中にあっても、続きの行にまたがっていても照合する
- `（図から読み取り）` を含む行は照合しない
- 見つからない引用と、引用符がない・閉じていないために照合できない引用を、行番号つきで出す

終了コード: 0 = すべて一致、1 = 見つからない引用か、照合できない引用がある、2 = 引数の誤り
"""
from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

LABEL = re.compile(r"原文(?:\*\*)?[：:](?:\*\*)?\s*")
# 1行で書いた引用。中に引用符があっても、行末か根拠の場所の前にある閉じの引用符までを取る
QUOTE = re.compile(r"[\"“](.+?)[\"”](?=\s*(?:$|〔|（|\())")
PAIRS = {"「": "」", "『": "』"}
# 続きの行とみなさない行。空行、見出し、表、箇条書きの次の項目
BREAK = re.compile(r"^[\s>]*(?:$|[#|]|[-*+]\s|\d+[.)]\s)")

TRANSLATE = str.maketrans({
    "“": '"', "”": '"', "„": '"', "‘": "'", "’": "'", "′": "'",
    "–": "-", "—": "-", "−": "-", "‐": "-", "‑": "-",
    "­": None,
})


def normalize(s: str) -> str:
    s = unicodedata.normalize("NFKC", s)  # 合字（ﬁ）や全角英数をそろえる
    s = s.translate(TRANSLATE)
    s = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", s)  # 行末のハイフンでの分割
    s = re.sub(r"\s+", " ", s)
    return s.strip().lower()


def squash(s: str) -> str:
    """空白を全部消した形。2段組みなどで空白の位置がずれる場合の予備の比較に使う。"""
    return re.sub(r"[\s\-]", "", s)


def closing(text: str) -> int | None:
    """text の先頭にある開きの引用符と組になる、閉じの引用符の位置を返す。なければ None。"""
    depth = 0
    for i, c in enumerate(text):
        if text[0] in PAIRS:
            depth += (c == text[0]) - (c == PAIRS[text[0]])
        elif c == "“":
            depth += 1
        elif c == "”":
            depth -= 1
        elif c == '"':
            # 前が空白か開きの括弧で、後ろに文字が続くものを開き、ほかを閉じとみなす
            opens = (i == 0 or text[i - 1].isspace() or text[i - 1] in "([") and not text[i + 1 : i + 2].isspace()
            depth += 1 if opens else -1
        if depth <= 0:
            return i
    return None


def find_quotes(lines: list[str]):
    """`原文：` の引用を (行番号, 引用した文, 引用の前後の文字) で返す。引用した文を取り出せないときは None にする。"""
    for i, line in enumerate(lines):
        labels = list(LABEL.finditer(line))
        for k, label in enumerate(labels):
            last = k + 1 == len(labels)
            rest = line[label.end() : None if last else labels[k + 1].start()]
            block = [rest]
            if last:
                for following in lines[i + 1 :]:
                    if BREAK.match(following) or LABEL.search(following):
                        break
                    block.append(re.sub(r"^[\s>]+", "", following))
            text = "\n".join(block).lstrip()
            end = closing(text) if text[:1] in ("“", '"', *PAIRS) else None
            m = QUOTE.match(rest)
            # 引用の途中で切って残りを照合しないことがないよう、2つの取り方のうち長いほうを使う（中の「"語" (略語)」で切れることがある）
            if m and m.end() - 1 > (end or 0):
                yield i + 1, m.group(1), line
            elif end:
                yield i + 1, text[1:end], line + text[end:].split("\n")[0]
            elif text[:1] in ("“", '"', *PAIRS) or not line[: label.start()].strip(" >-*"):
                # 行の頭の「原文：」は引用の書き方なので、引用符がなければ知らせる。文の途中の「原文：」は、ふつうの語とみなす
                yield i + 1, None, line


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    report, paper = Path(sys.argv[1]), Path(sys.argv[2])
    if not report.is_file() or not paper.is_file():
        print("ファイルが見つからない", file=sys.stderr)
        return 2

    body = normalize(paper.read_text(encoding="utf-8", errors="replace"))
    body_sq = squash(body)

    total, missing, unread, skipped = 0, [], [], 0
    for no, quote, around in find_quotes(report.read_text(encoding="utf-8").splitlines()):
        if "図から読み取り" in around:
            skipped += 1
            continue
        total += 1
        if quote is None:
            unread.append(no)
            continue
        q = normalize(quote).rstrip(".…").strip()
        # 「...」「[...]」で省略した引用は、前後の断片がそれぞれ本文にあればよい
        parts = [p.strip() for p in re.split(r"\[\s*\.\.\.\s*\]|\.\.\.", q) if p.strip()]
        ok = all(p in body or squash(p) in body_sq for p in parts)
        if not ok:
            missing.append((no, quote))

    failed = len(missing) + len(unread)
    part = f"、照合できない {len(unread)}件" if unread else ""
    print(f"引用 {total}件のうち一致 {total - failed}件、不一致 {len(missing)}件{part}（図から読み取り {skipped}件は対象外）")
    for no, q in missing:
        q = " ".join(q.split())
        short = q if len(q) <= 120 else q[:117] + "..."
        print(f"  L{no}: \"{short}\"")
    for no in unread:
        print(f"  L{no}: 引用符がないか、閉じていない。原文を \"...\" で囲む")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
