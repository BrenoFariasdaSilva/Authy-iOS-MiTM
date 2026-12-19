"""Synthetic boundary cases across decryption, export, and QR rendering."""
import base64
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from urllib.parse import parse_qs, urlsplit

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

import decrypt
import generate_qr_codes
import generate_uris
from test_credentials import token


PASSWORD = "synthetic password"


class PipelineRegressions(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def capture(self, *entries):
        source = self.root / "capture.json"
        source.write_text(json.dumps({"authenticator_tokens": entries}))
        return source

    def decrypt(self, source, password=PASSWORD):
        destination = self.root / "decrypted.json"
        with contextlib.redirect_stdout(io.StringIO()):
            decrypt.process_authenticator_data(source, destination, password)
        return json.loads(destination.read_text())["decrypted_authenticator_tokens"]

    def test_null_iv_and_binary_seed_round_trip(self):
        plain = token(unique_id="plain")
        binary = token(bytes(range(1, 17)), seed_encoding="raw", unique_id="binary",
                       name="binary@example.test", issuer="Dummy")
        credentials = self.decrypt(self.capture(plain, binary))
        self.assertEqual([entry["unique_id"] for entry in credentials], ["plain", "binary"])
        self.assertEqual(credentials[0]["decrypted_seed"], "JBSWY3DPEHPK3PXP")
        seed = credentials[1]["decrypted_seed"]
        self.assertEqual(base64.b32decode(seed + "=" * (-len(seed) % 8)),
                         bytes(range(1, 17)))

    def test_wrong_password_missing_field_and_invalid_padding_leave_no_export(self):
        # Encrypt a full block of zero bytes: valid AES-CBC, invalid PKCS#7 padding.
        key = PBKDF2HMAC(algorithm=hashes.SHA1(), length=32,
                         salt=b"synthetic salt", iterations=1000).derive(PASSWORD.encode())
        encryptor = Cipher(algorithms.AES(key), modes.CBC(bytes(16))).encryptor()
        invalid_padding = base64.b64encode(encryptor.update(bytes(16)) + encryptor.finalize()).decode()
        missing = token(unique_id="missing")
        del missing["salt"]
        for label, entries, password, reason in (
            ("wrong password", [token()], "wrong dummy password", "invalid padding or backup password"),
            ("missing field", [token(), missing], PASSWORD, "missing salt"),
            ("invalid padding", [token(encrypted_seed=invalid_padding)], PASSWORD,
             "invalid padding or backup password"),
            ("corrupt ciphertext", [token(encrypted_seed="%%%")], PASSWORD, "invalid ciphertext"),
        ):
            with self.subTest(label=label):
                source = self.capture(*entries)
                output = io.StringIO()
                with contextlib.redirect_stdout(output), self.assertRaisesRegex(
                        decrypt.CredentialError, "credential batch rejected"):
                    decrypt.process_authenticator_data(source, self.root / "decrypted.json", password)
                self.assertIn(reason, output.getvalue())
                self.assertNotIn(PASSWORD, output.getvalue())
                self.assertFalse((self.root / "decrypted.json").exists())

    def test_uri_and_qr_filename_collisions_preserve_both_accounts(self):
        credentials = self.decrypt(self.capture(
            token(unique_id="first", issuer="A&B: Co", name="a/b"),
            token(b"AAAAAAAAAAAAAAAA", unique_id="second", issuer="A&B: Co", name="a:b")))
        with contextlib.redirect_stdout(io.StringIO()):
            generate_uris.handle_uri_generation(
                {"success": True, "decrypted_authenticator_tokens": credentials},
                "Aegis", str(self.root / "URIs"))
        items = json.loads((self.root / "URIs.json").read_text())["URIs"]
        self.assertEqual(len(items), 2)
        self.assertEqual({item["name"] for item in items}, {"a/b", "a:b"})
        for item in items:
            parsed = urlsplit(item["uri"])
            self.assertIn("A%26B%3A%20Co", parsed.path)
            self.assertEqual(parse_qs(parsed.query)["issuer"], ["A&B: Co"])
        with contextlib.redirect_stderr(io.StringIO()):
            generate_qr_codes.generate_qr_codes_for_uris({"URIs": items}, self.root / "qr")
        images = sorted((self.root / "qr").glob("*.png"))
        self.assertEqual([path.name for path in images], ["0001_a_b.png", "0002_a_b.png"])
        self.assertTrue(all(path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n") for path in images))
        self.assertNotEqual(images[0].read_bytes(), images[1].read_bytes())

    def test_invalid_uri_stage_cannot_write_qr_or_destination_files(self):
        credential = self.decrypt(self.capture(token()))[0]
        credential["decrypted_seed"] = "corrupt"
        payload = {"success": True, "decrypted_authenticator_tokens": [credential]}
        with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(decrypt.CredentialError):
            generate_uris.handle_uri_generation(payload, "Proton Authenticator", str(self.root / "URIs"))
        self.assertFalse((self.root / "URIs.json").exists())
        self.assertFalse((self.root / "proton_authenticator.json").exists())
        with self.assertRaises(decrypt.CredentialError):
            generate_qr_codes.generate_qr_codes_for_uris(
                {"URIs": [{"name": "dummy", "uri": "otpauth://totp/dummy?secret=corrupt"}]},
                self.root / "qr")
        self.assertFalse((self.root / "qr").exists())


if __name__ == "__main__":
    unittest.main()
