import base64
import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, unquote, urlsplit

from cryptography.hazmat.primitives import hashes, padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

import decrypt
import generate_uris
import generate_qr_codes


def token(seed=b"JBSWY3DPEHPK3PXP", **changes):
    password, salt, iv = "synthetic password", "synthetic salt", bytes(16)
    key = PBKDF2HMAC(algorithm=hashes.SHA1(), length=32,
                     salt=salt.encode(), iterations=1000).derive(password.encode())
    padder = padding.PKCS7(128).padder()
    padded = padder.update(seed) + padder.finalize()
    encryptor = Cipher(algorithms.AES(key), modes.CBC(iv)).encryptor()
    encrypted = encryptor.update(padded) + encryptor.finalize()
    result = {"unique_id": "synthetic-1", "account_type": "authenticator", "name": "a_B:C /user", "issuer": "ACME & Sons",
              "digits": 6, "key_derivation_iterations": 1000,
              "encrypted_seed": base64.b64encode(encrypted).decode(), "salt": salt,
              "unique_iv": None}
    result.update(changes)
    return result


class CredentialTests(unittest.TestCase):
    def test_success_and_uri_roundtrip(self):
        first = decrypt.decrypt_all_tokens([token()], "synthetic password")
        uris, names = generate_uris.convert_to_uris(
            {"success": True, "decrypted_authenticator_tokens": first}, "Aegis")
        parsed = urlsplit(uris[0])
        self.assertEqual(unquote(parsed.path), "/ACME & Sons:a_B:C /user")
        self.assertEqual(names, ["a_B:C /user"])
        self.assertEqual(parse_qs(parsed.query), {"secret": ["JBSWY3DPEHPK3PXP"],
            "issuer": ["ACME & Sons"], "algorithm": ["SHA1"], "digits": ["6"], "period": ["30"]})

    def test_raw_bytes_mapping(self):
        raw = bytes(range(1, 17))
        result = decrypt.decrypt_all_tokens([token(raw, seed_encoding="raw")], "synthetic password")
        self.assertEqual(base64.b32decode(result[0]["decrypted_seed"] + "=" * (-len(result[0]["decrypted_seed"]) % 8)), raw)
        with self.assertRaises(decrypt.CredentialError):
            decrypt.decode_decrypted_seed(raw)

    def test_rejections(self):
        cases = [
            (token(), "wrong password"),
            (token(unique_iv="bad"), "synthetic password"),
            (token(encrypted_seed="%%%"), "synthetic password"),
            (token(seed_encoding="hex"), "synthetic password"),
            (token(b"\xff\x80"), "synthetic password"),
            (token(b"INVALID01"), "synthetic password"),
            (token(digits=7), "synthetic password"),
            (token(token_type="hotp"), "synthetic password"),
            (token(algorithm="SHA256"), "synthetic password"),
        ]
        missing = token()
        del missing["salt"]
        cases.append((missing, "synthetic password"))
        for entry, password in cases:
            with self.subTest(entry=entry.get("token_type", "totp"), password=password):
                with contextlib.redirect_stdout(io.StringIO()):
                    with self.assertRaises(decrypt.CredentialError):
                        decrypt.decrypt_all_tokens([entry], password)
        self.assertEqual(decrypt.decrypt_all_tokens([token(digits=7, algorithm="SHA256", period=45)],
                                                  "synthetic password")[0]["period"], 45)

    def test_duplicate_labels_are_preserved(self):
        second = token(unique_id="synthetic-2")
        credentials = decrypt.decrypt_all_tokens([token(), second], "synthetic password")
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "URIs")
            with contextlib.redirect_stdout(io.StringIO()):
                generate_uris.handle_uri_generation(
                    {"success": True, "decrypted_authenticator_tokens": credentials}, "Aegis", path)
            with open(path + ".json") as source:
                items = json.load(source)["URIs"]
            self.assertEqual([item["name"] for item in items], ["a_B:C /user"] * 2)
            self.assertEqual((Path(path).parent / "aegis_uris.txt").read_text().count("otpauth://"), 2)
            self.assertTrue(generate_qr_codes.validate_uris_data({"URIs": items}))
            with patch("generate_qr_codes.qrcode.make") as image:
                with contextlib.redirect_stderr(io.StringIO()):
                    generate_qr_codes.generate_qr_codes_for_uris({"URIs": items}, os.path.join(directory, "qr"))
                self.assertEqual(image.call_count, 2)
                self.assertEqual(len(os.listdir(os.path.join(directory, "qr"))), 2)

    def test_end_to_end_failure_has_no_exports_or_success(self):
        with tempfile.TemporaryDirectory() as directory:
            source = os.path.join(directory, "authenticator_tokens.json")
            target = os.path.join(directory, "decrypted_tokens.json")
            with open(source, "w") as output:
                json.dump({"authenticator_tokens": [token(), token(unique_id="bad-2", encrypted_seed="%%%") ]}, output)
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                with self.assertRaises(decrypt.CredentialError):
                    decrypt.process_authenticator_data(source, target, "synthetic password")
            self.assertNotIn("success", output.getvalue().lower())
            self.assertNotIn("synthetic password", output.getvalue())
            self.assertFalse(os.path.exists(target))
            self.assertEqual(os.listdir(directory), ["authenticator_tokens.json"])

    def test_uri_rejects_unvalidated_seed(self):
        credential = decrypt.decrypt_all_tokens([token()], "synthetic password")[0]
        credential["decrypted_seed"] = "Decryption failed: bad password"
        with self.assertRaises(decrypt.CredentialError):
            generate_uris.convert_to_uris({"success": True,
                "decrypted_authenticator_tokens": [credential]}, "Proton Authenticator")


if __name__ == "__main__":
    unittest.main()
