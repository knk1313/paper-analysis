"""skills/paper-analysis/scripts/ の動作を確かめるテスト。

論文は架空のもの（tests/fixtures/）を使う。実在の論文の本文やレポートはリポジトリに入れない。
実行：python3 -m unittest discover -s tests
"""
from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "paper-analysis" / "scripts"
FIXTURES = Path(__file__).resolve().parent / "fixtures"


def run(script: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPTS / script), *args], capture_output=True, text=True)


class CheckQuotesTest(unittest.TestCase):
    def test_all_quotes_match(self):
        r = run("check_quotes.py", str(FIXTURES / "report.md"), str(FIXTURES / "paper.txt"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("不一致 0件", r.stdout)
        # 図から読み取った引用は照合しない
        self.assertIn("図から読み取り 1件", r.stdout)

    def test_missing_quote_is_reported(self):
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / "bad.md"
            bad.write_text('> 原文："This sentence is not in the paper."\n', encoding="utf-8")
            r = run("check_quotes.py", str(bad), str(FIXTURES / "paper.txt"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("L1:", r.stdout)

    def check(self, md: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "r.md"
            p.write_text(md, encoding="utf-8")
            return run("check_quotes.py", str(p), str(FIXTURES / "paper.txt"))

    def test_quote_is_checked_wherever_it_is_written(self):
        # 論文にない引用を、照合せずに成功で終わらせない
        for md in (
            '原文："Not in the paper" と著者は述べている〔p.1〕。\n',
            '| 主張 | 原文："Not in the paper" |\n',
            '- 結果である\n  原文："Not in\n  the paper"\n',
            '> 原文："Not in\n> the paper"\n',
            '> 原文：「論文にない文」\n',
            '> **原文：** "Not in the paper"\n',
            '> 原文："the "best" model is not in the paper" である\n',
        ):
            with self.subTest(md):
                r = self.check(md)
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn("引用 1件のうち一致 0件、不一致 1件", r.stdout)

    def test_matching_quote_passes_in_the_same_places(self):
        for md in (
            '原文："The correlation with human ratings was 0.91" と著者は述べている〔p.2〕。\n',
            '| 主張 | 原文："Our method improves coverage of minority opinions" |\n',
            '> 原文："Our method improves coverage of\n> minority opinions in every setting we tested."\n>\n> 続きの段落\n',
            '> 原文："Our method improves coverage [...] in every setting we tested"\n',
            '> 原文：\n> "Our method improves coverage of minority opinions"\n',
        ):
            with self.subTest(md):
                r = self.check(md)
                self.assertEqual(r.returncode, 0, r.stdout)
                self.assertIn("引用 1件のうち一致 1件、不一致 0件", r.stdout)

    def test_parenthesis_after_inner_quote_marks_does_not_end_the_quote(self):
        # 引用の中の「"語" (略語)」で切ると、残りを照合しないまま「一致」になる
        with tempfile.TemporaryDirectory() as d:
            paper, report = Path(d) / "paper.txt", Path(d) / "r.md"
            paper.write_text('We use the "base" (12-layer) model for all runs.', encoding="utf-8")
            for quote, code in (
                ('"We use the "base" (24-layer) model and beat every baseline"', 1),
                ('"We use the "base" (24-layer) model" である', 1),
                ('"We use the "base" (24-layer)\n> model"', 1),
                ('"We use the "base" (12-layer) model for all runs"〔p.1〕', 0),
                ('"We use the "base" (12-layer)\n> model" (p.1)', 0),
                ('"We use the "base""〔p.1〕。著者は"base"〔p.1〕と呼ぶ', 0),
            ):
                with self.subTest(quote):
                    report.write_text(f"> 原文：{quote}\n", encoding="utf-8")
                    r = run("check_quotes.py", str(report), str(paper))
                    self.assertEqual(r.returncode, code, r.stdout)
                    self.assertIn("引用 1件", r.stdout)

    def test_unreadable_quote_is_reported(self):
        for md in ("> 原文：Our method improves coverage\n", '> 原文："Our method improves coverage\n'):
            with self.subTest(md):
                r = self.check(md)
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn("照合できない 1件", r.stdout)
                self.assertIn("L1: 引用符がないか、閉じていない", r.stdout)

    def test_label_in_prose_is_not_a_quote(self):
        r = self.check("訳語には原語を添えた（原文：coverage）。\n")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("引用 0件", r.stdout)

    def test_figure_quote_over_two_lines_is_skipped(self):
        r = self.check('> 原文："Accuracy by\n> city"（図から読み取り）\n')
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("図から読み取り 1件", r.stdout)

    def test_bad_arguments(self):
        r = run("check_quotes.py", "only-one-arg")
        self.assertEqual(r.returncode, 2)


def render(md_path: Path, out: Path, *opts: str) -> subprocess.CompletedProcess:
    """HTMLへの変換（md-renderer で作った render.mjs の DADS のテーマ）を動かす。"""
    return subprocess.run(
        ["node", str(SCRIPTS / "render.mjs"), str(md_path), str(out), "--theme", "dads", "--date", "2026-12-02", *opts],
        capture_output=True,
        text=True,
    )


class RenderHtmlTest(unittest.TestCase):
    """変換そのもののテストは md-renderer にある。ここでは、スキルの手順どおりに動かして、要るものが出るかを確かめる。"""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        out = Path(self.tmp.name) / "report.html"
        r = render(FIXTURES / "report.md", out, "--footer", "〔 〕は根拠の場所を示します。")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.html = out.read_text(encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_no_placeholders_left(self):
        self.assertNotIn("{{", self.html)

    def test_title_and_sections(self):
        self.assertIn("<title>Sample Paper on Deliberation Summaries</title>", self.html)
        self.assertIn('<h2 id="s1">書誌情報</h2>', self.html)

    def test_toc_with_four_sections(self):
        # 目次は、節が4つ以上のときに付く（md-renderer の決まり）
        with tempfile.TemporaryDirectory() as d:
            src, out = Path(d) / "r.md", Path(d) / "r.html"
            src.write_text("# 題\n\n" + "".join(f"## 節{i}\n\n本文\n\n" for i in range(1, 5)), encoding="utf-8")
            self.assertEqual(render(src, out).returncode, 0)
            self.assertIn('<a href="#s1">節1</a>', out.read_text(encoding="utf-8"))

    def test_parts_are_rendered(self):
        self.assertIn('<span class="cite">〔p.2 §3〕</span>', self.html)
        self.assertIn('<span class="quote-label">原文</span>', self.html)
        self.assertIn('<span class="note-label">論文外の補足</span>', self.html)
        self.assertIn('<td class="num">0.91</td>', self.html)
        # 入れ子の箇条書き
        self.assertRegex(self.html, r"<li>[^<]*<span class=\"cite\">[^<]*</span><ul><li>")

    def test_footer(self):
        self.assertIn('<footer class="page"><p>', self.html)
        self.assertIn("は根拠の場所を示します。</p></footer>", self.html)

    def test_dark_mode(self):
        self.assertIn("prefers-color-scheme: dark", self.html)
        self.assertIn(':root[data-theme="dark"]', self.html)


class RenderLooseListTest(unittest.TestCase):
    """番号のあとに空白がない番号付きの行の扱い。"""

    def body(self, md: str) -> str:
        with tempfile.TemporaryDirectory() as d:
            src, out = Path(d) / "r.md", Path(d) / "r.html"
            src.write_text("# 題\n\n## 節\n\n" + md, encoding="utf-8")
            r = render(src, out)
            self.assertEqual(r.returncode, 0, r.stderr)
            html = out.read_text(encoding="utf-8")
        return html[html.index("<main>"):html.index("</main>")]

    def test_consecutive_lines_become_list(self):
        html = self.body("1.単語を1つ読む\n2.表にあれば頻度を1増やす\n3．なければ頻度1で登録する\n")
        self.assertIn("<ol><li>単語を1つ読む</li><li>表にあれば頻度を1増やす</li><li>なければ頻度1で登録する</li></ol>", html)

    def test_list_after_paragraph_line(self):
        html = self.body("手順は次のとおりである。\n1.読む\n2.登録する\n")
        self.assertIn("<p>手順は次のとおりである。</p><ol><li>読む</li><li>登録する</li></ol>", html)

    def test_single_line_stays_paragraph(self):
        html = self.body("1.読むだけの手順である。\n")
        self.assertIn("<p>1.読むだけの手順である。</p>", html)

    def test_decimal_number_is_not_list(self):
        html = self.body("1.5倍に向上した。\n2.0倍の条件もある。\n")
        self.assertNotIn("<ol>", html)

    def test_code_block_is_untouched(self):
        html = self.body("```\n1.読む\n2.登録する\n```\n")
        self.assertIn("<pre><code>1.読む\n2.登録する</code></pre>", html)


class RenderReportNotationTest(unittest.TestCase):
    """レポートの型どおりに書いた原稿で起きやすい記法。render.mjs が md-renderer の古い版に戻ると落ちる。"""

    body = RenderLooseListTest.body

    def test_doi_with_parentheses(self):
        html = self.body("| 項目 | 内容 |\n| --- | --- |\n| 識別子 | [DOI](https://doi.org/10.1016/S0000-0000(20)00000-0) |\n")
        self.assertIn('href="https://doi.org/10.1016/S0000-0000(20)00000-0"', html)

    def test_link_text_with_brackets(self):
        html = self.body("[[2401.01234] 架空の論文](https://arxiv.org/abs/2401.01234)\n")
        self.assertIn('href="https://arxiv.org/abs/2401.01234"', html)
        self.assertIn(">[2401.01234] 架空の論文</a>", html)

    def test_numbers_continue_after_quote(self):
        html = self.body('1. 主張1\n\n> 原文："A."\n\n2. 主張2\n')
        self.assertIn('<ol start="2"><li>主張2</li></ol>', html)

    def test_guidance_comment_after_paragraph_is_dropped(self):
        html = self.body("主な結果である。\n<!-- 著者の解釈は書き分ける -->\n")
        self.assertNotIn("書き分ける", html)

    def test_code_block_in_list_item(self):
        html = self.body("- 式\n\n  ```\n  a = 1\n  b = 2\n  ```\n- 次\n")
        self.assertIn("<pre><code>a = 1\nb = 2</code></pre>", html)


class ProofFilterTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("proof", SCRIPTS / "proof.py")
        cls.proof = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.proof)

    def test_numbers_from_paper_are_not_fixed(self):
        self.assertTrue(self.proof.known_false_positive({"rule_id": "NOT-012", "excerpt": "1350"}))

    def test_variable_names_are_not_typos(self):
        self.assertTrue(self.proof.known_false_positive({"rule_id": "NOT-036", "excerpt": "kの値は記載がない"}))

    def test_real_violation_is_kept(self):
        self.assertFalse(self.proof.known_false_positive({"rule_id": "FW-008", "excerpt": "べき"}))

    def test_quote_and_citation_are_protected(self):
        self.assertTrue(self.proof.protected('> 原文："It works."', 3, "It"))
        self.assertTrue(self.proof.protected("結果である〔p.2 §3〕。", None, "p.2 §3"))
        self.assertFalse(self.proof.protected("結果であるべき。", 6, "べき"))

    def test_same_character_outside_citation_is_kept(self):
        # 「〔p.2 §3〕」の中の空白と同じ文字だからといって、文のほうの指摘まで外さない
        line = "正解率は 91.2%だった〔p.2 §3〕。"
        self.assertFalse(self.proof.protected(line, line.index(" ") + 1, " "))
        self.assertTrue(self.proof.protected(line, line.rindex(" ") + 1, " "))

    def test_docs_rules_is_found_in_every_place_claude_installs_it(self):
        # 同期されたプラグインの置き場所（synced）は、claude.aiで入れたスキルをクラウドのClaude Codeなどで使うときのもの
        places = [
            ".claude/plugins/synced/0000_1111/docs-rules/skills/docs-rules",
            ".claude/plugins/cache/docs-rules/docs-rules/0.8.4/skills/docs-rules",
            ".claude/plugins/marketplaces/docs-rules/skills/docs-rules",
            ".claude/skills/docs-rules",
        ]
        for place in places:
            with self.subTest(place), tempfile.TemporaryDirectory() as home:
                score = Path(home) / place / "evaluators" / "score.mjs"
                score.parent.mkdir(parents=True)
                score.touch()
                with mock.patch.dict(os.environ, {"HOME": home, "USERPROFILE": home, "DOCS_RULES_SCORE": ""}):
                    self.assertEqual(self.proof.find_score(None), score)


if __name__ == "__main__":
    unittest.main()
