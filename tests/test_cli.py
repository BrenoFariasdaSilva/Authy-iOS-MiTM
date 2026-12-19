"""Synthetic end-to-end coverage for the unified entry point."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from test_credentials import token

SCRIPT = Path(__file__).resolve().parents[1] / "main.py"
PASSWORD = "synthetic password"


class CliTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.capture = self.root / "capture.json"
        self.capture.write_text(json.dumps({"authenticator_tokens": [token()]}))
        self.destination = self.root / "private"

    def run_cli(self, *args, input_text="", password=PASSWORD):
        env = dict(os.environ)
        env.pop("AUTHY_INPUT", None)
        env.pop("AUTHY_OUTPUT_DIR", None)
        if password is None:
            env.pop("BACKUP_PASSWORD", None)
        else:
            env["BACKUP_PASSWORD"] = password
        result = subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                                input=input_text, text=True, capture_output=True, env=env,
                                cwd=self.root, timeout=30)
        self.assertNotIn(PASSWORD, result.stdout + result.stderr)
        self.assertNotIn("otpauth://", result.stdout + result.stderr)
        return result

    def test_help_and_preflight(self):
        for args in ((), ("check",), ("decrypt",), ("export",), ("verify",)):
            with self.subTest(args=args):
                self.assertEqual(self.run_cli(*args, "--help").returncode, 0)
        self.assertEqual(self.run_cli("check", "--input", self.capture).returncode, 0)
        self.capture.write_text('{"authenticator_tokens": [{}]}')
        self.assertNotEqual(self.run_cli("check", "--input", self.capture).returncode, 0)

    def test_noninteractive_pipeline_and_existing_outputs(self):
        self.assertEqual(self.run_cli("decrypt", "--input", self.capture,
                                      "--output-dir", self.destination).returncode, 0)
        decrypted = self.destination / "decrypted_tokens.json"
        self.assertTrue(decrypted.exists())
        result = self.run_cli("export", "--input", decrypted, "--output-dir", self.destination,
                              "--target", "Proton Authenticator")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual({p.name for p in self.destination.iterdir()},
                         {"decrypted_tokens.json", "URIs.json", "URIs.txt", "proton_authenticator.json"})
        again = self.run_cli("export", "--input", decrypted, "--output-dir", self.destination,
                             "--target", "Proton Authenticator")
        self.assertNotEqual(again.returncode, 0)
        self.assertNotIn("Export completed", again.stdout)
        self.assertNotEqual(self.run_cli("decrypt", "--input", self.capture,
                                          "--output-dir", self.destination).returncode, 0)

    def test_failure_statuses(self):
        cases = [
            ("decrypt", "--input", self.root / "missing.json", "--output-dir", self.destination),
            ("decrypt", "--input", self.capture, "--output-dir", self.destination),
            ("export", "--input", self.root / "missing.json", "--output-dir", self.destination,
             "--target", "Aegis"),
            ("export", "--input", self.capture, "--output-dir", self.destination,
             "--target", "unsupported"),
            ("verify", "--input", self.root / "missing.json"),
        ]
        for index, case in enumerate(cases):
            with self.subTest(index=index):
                result = self.run_cli(*case, password="wrong password" if index == 1 else PASSWORD)
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn("completed", result.stdout.lower())
        self.assertFalse((self.destination / "decrypted_tokens.json").exists())

    def test_interactive_and_cancelled_prompt(self):
        answers = f"{self.capture}\n1\nn\n"
        env = dict(os.environ, BACKUP_PASSWORD=PASSWORD, AUTHY_OUTPUT_DIR=str(self.destination))
        result = subprocess.run([sys.executable, str(SCRIPT)], input=answers, text=True,
                                capture_output=True, env=env, cwd=self.root, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertFalse((self.destination / "Generated QR Codes").exists())
        cancelled = self.run_cli(input_text="")
        self.assertNotEqual(cancelled.returncode, 0)
        self.assertNotIn("Migration completed", cancelled.stdout)

    def test_qr_and_verify_modes(self):
        self.assertEqual(self.run_cli("decrypt", "--input", self.capture,
                                      "--output-dir", self.destination).returncode, 0)
        decrypted = self.destination / "decrypted_tokens.json"
        self.assertEqual(self.run_cli("export", "--input", decrypted,
                                      "--output-dir", self.destination, "--target", "2FA",
                                      "--qr").returncode, 0)
        self.assertTrue((self.destination / "twofas_backup.2fas").exists())
        images = list((self.destination / "Generated QR Codes").glob("*.png"))
        self.assertEqual(len(images), 1)
        self.assertEqual(images[0].read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
        # A comparison requires a masked terminal; captured stdin cannot silently pass.
        verification = self.run_cli("verify", "--input", decrypted)
        self.assertNotEqual(verification.returncode, 0)
        self.assertNotIn("Migration completed", verification.stdout)

    def test_partial_failure_and_qr_opt_in(self):
        self.assertEqual(self.run_cli("decrypt", "--input", self.capture,
                                      "--output-dir", self.destination).returncode, 0)
        decrypted = self.destination / "decrypted_tokens.json"
        # A pre-existing QR path makes the optional stage fail after URI export.
        (self.destination / "Generated QR Codes").write_text("collision")
        failed = self.run_cli("export", "--input", decrypted, "--output-dir", self.destination,
                              "--target", "Aegis", "--qr")
        self.assertNotEqual(failed.returncode, 0)
        self.assertNotIn("Export completed", failed.stdout)
        self.assertTrue((self.destination / "URIs.json").exists())


if __name__ == "__main__":
    unittest.main()
