import io
import os
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from experiments.brief_agent.brief import main, read_source


class BriefTests(unittest.TestCase):
    def test_source_access_is_scoped(self):
        self.assertIn("unavailable", read_source("incident-42", ["release-notes"]))

    def test_draft_revision_and_repeated_publish(self):
        with TemporaryDirectory() as folder:
            previous = Path.cwd()
            os.chdir(folder)
            self.addCleanup(os.chdir, previous)
            try:

                def generate(prompt, approved_ids):
                    if "incident-42" in approved_ids:
                        self.assertIn("Original brief", prompt)
                        return "# Revised brief"
                    return "# Original brief"

                with redirect_stdout(io.StringIO()):
                    for args in (["draft"], ["revise"]):
                        with patch("sys.argv", ["brief", *args]):
                            main(generate)
                    with (
                        patch("sys.argv", ["brief", "publish", "--version", "2"]),
                        patch("builtins.input", return_value="yes"),
                    ):
                        main(generate)
                        main(generate)

                self.assertEqual(Path("drafts/v1/brief.md").read_text(), "# Original brief")
                self.assertEqual(Path("drafts/v2/brief.md").read_text(), "# Revised brief")
                self.assertEqual(Path("published/v2/brief.md").read_text(), "# Revised brief")
                self.assertEqual(len(list(Path("published").rglob("*.md"))), 1)
            finally:
                os.chdir(previous)
