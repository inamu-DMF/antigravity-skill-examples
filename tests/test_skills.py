"""Tests for the three connected report-creation skills and build_report_pptx.py."""

import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / ".agents" / "skills" / "report-pptx-builder" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import build_report_pptx  # noqa: E402


class SkillMetadataTests(unittest.TestCase):
    SKILLS_DIR = REPO_ROOT / ".agents" / "skills"

    def test_three_skill_types_exist(self) -> None:
        self.assertTrue((self.SKILLS_DIR / "report-slide-style" / "SKILL.md").is_file())
        self.assertTrue((self.SKILLS_DIR / "report-slide-draft" / "SKILL.md").is_file())
        self.assertTrue((self.SKILLS_DIR / "report-slide-draft" / "examples").is_dir())
        self.assertGreaterEqual(
            len(list((self.SKILLS_DIR / "report-slide-draft" / "examples").glob("*.md"))), 2
        )
        self.assertTrue((self.SKILLS_DIR / "report-pptx-builder" / "SKILL.md").is_file())
        self.assertTrue(
            (self.SKILLS_DIR / "report-pptx-builder" / "scripts" / "build_report_pptx.py").is_file()
        )

    def test_frontmatter_name_matches_folder(self) -> None:
        for skill_dir in sorted(self.SKILLS_DIR.iterdir()):
            if not skill_dir.is_dir():
                continue
            text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"))
            self.assertIn(f"name: {skill_dir.name}\n", text)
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


if __name__ == "__main__":
    unittest.main()
