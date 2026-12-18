"""Tests for the consolidated report-slide-creator skill and build_report_pptx.py."""

import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = REPO_ROOT / ".agents" / "skills" / "report-slide-creator"
SCRIPTS_DIR = SKILL_DIR / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import build_report_pptx  # noqa: E402


class SkillMetadataTests(unittest.TestCase):
    def test_consolidated_skill_structure(self) -> None:
        self.assertTrue((SKILL_DIR / "SKILL.md").is_file())
        self.assertTrue((SKILL_DIR / "examples").is_dir())
        self.assertGreaterEqual(len(list((SKILL_DIR / "examples").glob("*.md"))), 2)
        self.assertTrue((SKILL_DIR / "scripts" / "build_report_pptx.py").is_file())

    def test_frontmatter_name_matches_folder(self) -> None:
        text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        self.assertIn("name: report-slide-creator\n", text)
        self.assertIn("description: ", text)


class ReportPptxBuilderTests(unittest.TestCase):
    def test_build_read_and_replace(self) -> None:
        spec = {
            "title": "2026年11月度 営業実績報告",
            "subtitle": "第一営業部 定例報告会",
            "slides": [
                {
                    "heading": "結論：売上は目標比108%で達成",
                    "bullets": ["月間売上：5,400万円", "新規契約件数：18件"],
                },
                {
                    "heading": "次月の打ち手",
                    "bullets": ["既存フォロー枠を週4時間確保"],
                },
            ],
        }
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            src = tmp_dir / "report.pptx"
            dst = tmp_dir / "report_next.pptx"

            count = build_report_pptx.build_report_pptx(spec, src)
            self.assertEqual(count, 3)

            slides = build_report_pptx.read_pptx(src)
            self.assertEqual(len(slides), 3)
            self.assertEqual(slides[0]["texts"], ["2026年11月度 営業実績報告", "第一営業部 定例報告会"])
            self.assertEqual(
                slides[1]["texts"],
                ["結論：売上は目標比108%で達成", "・月間売上：5,400万円", "・新規契約件数：18件", "2"],
            )

            replaced = build_report_pptx.replace_text_in_pptx(src, dst, "11月度", "12月度")
            self.assertEqual(replaced, 1)
            updated_slides = build_report_pptx.read_pptx(dst)
            self.assertEqual(updated_slides[0]["texts"][0], "2026年12月度 営業実績報告")

    def test_markdown_example_to_pptx(self) -> None:
        md_example = SKILL_DIR / "examples" / "monthly-sales-report.md"
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "monthly.pptx"
            spec = build_report_pptx.load_spec(md_example)
            count = build_report_pptx.build_report_pptx(spec, out)
            self.assertEqual(count, 4)
            slides = build_report_pptx.read_pptx(out)
            self.assertEqual(slides[0]["texts"][0], "2026年11月度 営業実績報告")
            self.assertIn("売上は目標比108%で達成", slides[1]["texts"][0])


if __name__ == "__main__":
    unittest.main()
