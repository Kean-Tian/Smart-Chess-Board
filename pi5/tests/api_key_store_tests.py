"""Private coaching key setup; temporary files only, no network or real keys."""
import contextlib
import getpass
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
import api_key_store


class KeyStoreTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.path = Path(temporary.name) / ".openrouter-key"
        self.key_path = patch.object(api_key_store, "KEY_FILE", self.path)
        self.key_path.start()
        self.addCleanup(self.key_path.stop)

    def test_key_can_be_created_reopened_and_replaced_privately(self):
        output = io.StringIO()
        for key in ("dummy-first-key", "dummy-replacement-key"):
            with patch.object(api_key_store.getpass, "getpass", return_value=key), \
                    contextlib.redirect_stdout(output):
                self.assertEqual(api_key_store.main(["--set-api-key"]), 0)
            self.assertEqual(api_key_store.load_api_key(), key)
            self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)
            self.assertNotIn(key, output.getvalue())

    def test_cancel_or_unhidden_input_does_not_replace_existing_key(self):
        api_key_store.save_api_key("dummy-existing-key")
        for error in (EOFError(), KeyboardInterrupt(), getpass.GetPassWarning("unsafe")):
            with patch.object(api_key_store.getpass, "getpass", side_effect=error), \
                    contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(api_key_store.main(["--set-api-key"]), 1)
            self.assertEqual(api_key_store.load_api_key(), "dummy-existing-key")

    def test_help_never_prompts_and_invalid_key_does_not_write(self):
        with patch.object(api_key_store.getpass, "getpass") as prompt, \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(api_key_store.main([]), 2)
            prompt.assert_not_called()
        with patch.object(api_key_store.getpass, "getpass", return_value=""), \
                contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(api_key_store.main(["--set-api-key"]), 1)
        self.assertFalse(self.path.exists())


if __name__ == "__main__":
    unittest.main()
