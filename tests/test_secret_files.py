import contextlib
import io
import os
import json
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest
import warnings
from getpass import GetPassWarning
from unittest.mock import patch

import decrypt
import generate_qr_codes
import main
import secret_files
from test_credentials import token


class SecretFileTests(unittest.TestCase):
    def test_default_directory_is_private_and_outside_source(self):
        directory = secret_files.output_dir()
        try:
            self.assertFalse(directory.resolve().is_relative_to(Path(__file__).resolve().parents[1]))
            if os.name == "posix":
                self.assertEqual(stat.S_IMODE(directory.stat().st_mode), 0o700)
        finally:
            directory.rmdir()

    def test_private_atomic_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as root:
            directory = secret_files.output_dir(Path(root) / "private")
            if os.name == "posix":
                self.assertEqual(stat.S_IMODE(directory.stat().st_mode), 0o700)
            secret_files.write_batch(directory, {"secret.txt": b"synthetic"})
            target = directory / "secret.txt"
            if os.name == "posix":
                self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o600)
            with self.assertRaises(FileExistsError):
                secret_files.write_batch(directory, {"secret.txt": b"changed"})
            self.assertEqual(target.read_bytes(), b"synthetic")
            self.assertEqual([p.name for p in directory.iterdir()], ["secret.txt"])

    def test_traversal_symlink_and_batch_cleanup(self):
        with tempfile.TemporaryDirectory() as root:
            directory = secret_files.output_dir(Path(root) / "private")
            with self.assertRaises(ValueError):
                secret_files.write_batch(directory, {"../escape": b"synthetic"})
            (directory / "existing").write_bytes(b"original")
            with self.assertRaises(FileExistsError):
                secret_files.write_batch(directory, {"new": b"synthetic", "existing": b"changed"})
            self.assertFalse((directory / "new").exists())
            self.assertEqual((directory / "existing").read_bytes(), b"original")
            (Path(root) / "link").symlink_to(directory, target_is_directory=True)
            with self.assertRaises(ValueError):
                secret_files.output_dir(Path(root) / "link")
            (directory / "target").symlink_to("existing")
            with self.assertRaises(FileExistsError):
                secret_files.write_batch(directory, {"target": b"changed"})
            self.assertEqual((directory / "existing").read_bytes(), b"original")

    def test_failure_mid_write_and_redaction(self):
        with tempfile.TemporaryDirectory() as root:
            directory = secret_files.output_dir(Path(root) / "private")
            original = secret_files.os.link
            count = 0
            def fail_second(*args, **kwargs):
                nonlocal count
                count += 1
                if count == 2:
                    raise OSError("synthetic secret in underlying error")
                return original(*args, **kwargs)
            with patch("secret_files.os.link", side_effect=fail_second):
                with self.assertRaises(OSError):
                    secret_files.write_batch(directory, {"one": b"synthetic", "two": b"synthetic"})
            self.assertEqual(list(directory.iterdir()), [])
            with patch.dict(os.environ, {"BACKUP_PASSWORD": "synthetic password"}):
                with patch("sys.argv", ["decrypt.py", "--input", "synthetic.json"]), patch("decrypt.getpass") as prompt, patch("decrypt.output_dir", return_value=directory), \
                     patch("decrypt.process_authenticator_data", side_effect=ValueError("synthetic password")), \
                     contextlib.redirect_stdout(io.StringIO()) as log:
                    self.assertEqual(decrypt.main(), 1)
                prompt.assert_not_called()
                self.assertNotIn("synthetic password", log.getvalue())

    def test_qr_requires_opt_in(self):
        with patch("sys.argv", ["generate_qr_codes.py"]), patch("generate_qr_codes.read_uris_file") as read, contextlib.redirect_stdout(io.StringIO()) as log:
            self.assertEqual(generate_qr_codes.main(), 1)
        read.assert_not_called()
        self.assertIn("reusable secrets", log.getvalue())

    def test_verbose_output_does_not_show_path(self):
        with patch.object(main, "VERBOSE", True), contextlib.redirect_stdout(io.StringIO()) as log:
            main.verify_filepath_exists("otpauth://synthetic-secret")
        self.assertNotIn("otpauth://", log.getvalue())

    def test_masked_prompt_rejects_echo_fallback(self):
        def warning(prompt):
            warnings.warn("Cannot hide input", GetPassWarning)
        with tempfile.TemporaryDirectory() as root, patch.dict(os.environ, {"BACKUP_PASSWORD": ""}), \
             patch("sys.argv", ["decrypt.py", "--input", "synthetic.json", "--output-dir", root]), \
             patch("decrypt.getpass", side_effect=warning), contextlib.redirect_stdout(io.StringIO()) as log:
            self.assertEqual(decrypt.main(), 1)
        self.assertNotIn("Cannot hide input", log.getvalue())

    def test_cli_synthetic_pipeline(self):
        repo = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as root:
            capture = Path(root) / "capture.json"
            capture.write_text(json.dumps({"authenticator_tokens": [token()]}))
            directory = Path(root) / "private"
            env = dict(os.environ, BACKUP_PASSWORD="synthetic password")
            commands = (["decrypt.py", "--input", str(capture), "--output-dir", str(directory)],
                        ["generate_uris.py", "--output-dir", str(directory)],
                        ["generate_qr_codes.py", "--generate", "--output-dir", str(directory)])
            for command in commands:
                result = subprocess.run([sys.executable, str(repo / command[0]), *command[1:]],
                                        input="1\n" if command[0] == "generate_uris.py" else "",
                                        text=True, capture_output=True, env=env, cwd=repo, timeout=30)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertNotIn("synthetic password", result.stdout + result.stderr)
                self.assertNotIn("otpauth://", result.stdout + result.stderr)
            self.assertEqual({p.name for p in directory.iterdir()},
                             {"decrypted_tokens.json", "URIs.json", "URIs.txt", "twofas_backup.2fas", "Generated QR Codes"})
            qr = list((directory / "Generated QR Codes").iterdir())
            self.assertEqual(len(qr), 1)
            self.assertEqual(qr[0].read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
            for path in [*directory.glob("*.json"), directory / "URIs.txt", *qr]:
                if os.name == "posix":
                    self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)


if __name__ == "__main__":
    unittest.main()
