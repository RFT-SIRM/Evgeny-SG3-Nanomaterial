from pathlib import Path
import unittest

from scripts.check_release import check_repository

ROOT = Path(__file__).resolve().parents[1]


class PublicReleaseMetadataTests(unittest.TestCase):
    def test_required_legal_and_project_files_are_present(self):
        self.assertEqual(check_repository(ROOT), [])

    def test_busl_parameters_are_explicit(self):
        text = (ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("Licensor: Evgeny Zaprudnov", text)
        self.assertIn("Additional Use Grant: None", text)
        self.assertIn("Change Date: December 3, 2030", text)

    def test_patent_notice_does_not_claim_a_filing(self):
        text = (ROOT / "PATENTS.md").read_text(encoding="utf-8").lower()
        self.assertIn("this repository does not identify a patent application number", text)
        self.assertIn("no patent licence", text)
        self.assertIn("do not describe e-sg3 as", text)

    def test_public_scope_identifies_published_research_and_limitations(self):
        status = (ROOT / "docs/RESEARCH_STATUS.md").read_text(encoding="utf-8")
        self.assertIn("includes the preliminary research note, rigidity script, numerical results", status)


if __name__ == "__main__":
    unittest.main()
