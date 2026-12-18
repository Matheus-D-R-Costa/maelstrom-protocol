"""Regressões do CLI usando uma wiki temporária, sem dependências externas."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PAGE = """---
titulo: "Exemplo"
tipo: wiki
status: draft
atualizado: 2026-12-07
decisoes: [D-001]
supersede: []
---

# Exemplo

Proposta com fonte atribuída.
"""


class WikiLintTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.docs = Path(self.temp.name) / "maelstrom-docs"
        (self.docs / "scripts").mkdir(parents=True)
        (self.docs / "wiki").mkdir()
        self.script = self.docs / "scripts" / "wiki-lint.py"
        shutil.copyfile(Path(__file__).with_name("wiki-lint.py"), self.script)
        (self.docs / "DECISIONS.md").write_text("# Decisões\n\nD-001\n", encoding="utf-8")
        (self.docs / "index.md").write_text("# Índice\n\n[Exemplo](wiki/exemplo.md)\n", encoding="utf-8")
        self.page = self.docs / "wiki" / "exemplo.md"
        self.page.write_text(PAGE, encoding="utf-8")

    def run_lint(self):
        return subprocess.run(
            [sys.executable, "-B", str(self.script), "--strict"],
            cwd=self.temp.name, capture_output=True, text=True, check=False,
        )

    def test_valid_maelstrom_wiki_from_another_working_directory(self):
        result = self.run_lint()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("1 páginas", result.stdout)
        self.assertIn("nenhum problema", result.stdout)

    def test_missing_wiki_is_an_error_even_with_an_index(self):
        self.page.unlink()
        self.page.parent.rmdir()
        result = self.run_lint()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("wiki", result.stdout)

    def test_supersede_is_mandatory(self):
        self.page.write_text(PAGE.replace("supersede: []\n", ""), encoding="utf-8")
        result = self.run_lint()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("supersede", result.stdout)

    def test_broken_link_is_reported(self):
        self.page.write_text(PAGE + "\n[Ausente](ausente.md)\n", encoding="utf-8")
        result = self.run_lint()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("link quebrado", result.stdout)

    def test_unknown_decision_is_reported(self):
        self.page.write_text(PAGE.replace("D-001", "D-999"), encoding="utf-8")
        result = self.run_lint()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("decisão inexistente D-999", result.stdout)

    def test_wikilinks_are_rejected_without_adrix_decision_ids(self):
        self.page.write_text(PAGE + "\n[[Exemplo]]\n", encoding="utf-8")
        result = self.run_lint()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("wikilink", result.stdout)
        self.assertNotIn("D-047", result.stdout)

    def test_adrix_financial_rules_are_not_maelstrom_rules(self):
        self.page.write_text(PAGE + "\nCitação histórica: PT-NF- e APY realista 17-22.\n", encoding="utf-8")
        result = self.run_lint()
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_absolute_file_link_is_rejected(self):
        self.page.write_text(PAGE + "\n[Local](file:///tmp/exemplo.md)\n", encoding="utf-8")
        result = self.run_lint()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("caminho absoluto", result.stdout)

    def test_existing_absolute_path_is_rejected(self):
        self.page.write_text(PAGE + f"\n[Local]({self.page})\n", encoding="utf-8")
        result = self.run_lint()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("caminho absoluto", result.stdout)

    def test_windows_absolute_path_is_rejected(self):
        self.page.write_text(PAGE + "\n[Local](C:/docs/exemplo.md)\n", encoding="utf-8")
        result = self.run_lint()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("caminho absoluto", result.stdout)


if __name__ == "__main__":
    unittest.main()
