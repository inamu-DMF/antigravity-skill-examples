"""Tests for the three example skills and pptx_helper.py."""

import tempfile
import unittest
from pathlib import Path

import sys

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / ".agents" / "skills" / "pptx-toolkit" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import pptx_helper  # noqa: E402


class SkillMetadataTests(unittest.TestCase):
    SKILLS_DIR = REPO_ROOT / ".agents" / "skills"

    def test_three_skill_types_exist(self) -> None:
        self.assertTrue((self.SKILLS_DIR / "company-slide-style" / "SKILL.md").is_file())
        self.assertTrue((self.SKILLS_DIR / "internal-announcement" / "SKILL.md").is_file())
        self.assertTrue((self.SKILLS_DIR / "internal-announcement" / "examples").is_dir())
        self.assertGreaterEqual(
            len(list((self.SKILLS_DIR / "internal-announcement" / "examples").glob("*.md"))), 2
        )
        self.assertTrue((self.SKILLS_DIR / "pptx-toolkit" / "SKILL.md").is_file())
        self.assertTrue((self.SKILLS_DIR / "pptx-toolkit" / "scripts" / "pptx_helper.py").is_file())

    def test_frontmatter_name_matches_folder(self) -> None:
        for skill_dir in sorted(self.SKILLS_DIR.iterdir()):
            if not skill_dir.is_dir():
                continue
            text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"))
            self.assertIn(f"name: {skill_dir.name}\n", text)
            self.assertIn("description: ", text)


class PptxHelperTests(unittest.TestCase):
    def test_create_read_and_replace(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            src = tmp_dir / "sample.pptx"
            dst = tmp_dir / "updated.pptx"

            pptx_helper.create_minimal_pptx(src, "月次報告", "売上目標を達成\n次月も継続")
            slides = pptx_helper.read_pptx(src)
            self.assertEqual(len(slides), 1)
            self.assertEqual(slides[0]["texts"], ["月次報告", "売上目標を達成", "次月も継続"])

            count = pptx_helper.replace_text_in_pptx(src, dst, "月次報告", "四半期報告")
            self.assertEqual(count, 1)
            updated_slides = pptx_helper.read_pptx(dst)
            self.assertEqual(
                updated_slides[0]["texts"], ["四半期報告", "売上目標を達成", "次月も継続"]
            )


if __name__ == "__main__":
    unittest.main()
