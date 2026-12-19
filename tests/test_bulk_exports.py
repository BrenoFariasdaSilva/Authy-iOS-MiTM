"""Synthetic schema and URI checks; these are not target-app import tests."""
import json
from pathlib import Path
import tempfile
import unittest
from urllib.parse import parse_qs, unquote, urlsplit

import decrypt
import generate_uris
from test_credentials import token


def batch(*entries):
    return {"success": True, "decrypted_authenticator_tokens": list(entries)}


class BulkExportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.first = decrypt.decrypt_all_tokens([token(name="user@x:y / ☃", issuer="A&B: Co")],
                                                "synthetic password")[0]
        self.second = decrypt.decrypt_all_tokens([token(b"AAAAAAAAAAAAAAAA",
                                                       unique_id="synthetic-2", name="user@x:y / ☃",
                                                       issuer="A&B: Co")], "synthetic password")[0]

    def export(self, target, *entries):
        generate_uris.handle_uri_generation(batch(*entries), target, str(self.root / "URIs"))

    def test_aegis_plaintext_and_duplicate_labels(self):
        self.export("Aegis", self.first, self.second)
        lines = (self.root / "aegis_uris.txt").read_text().splitlines()
        self.assertEqual(len(lines), 2)
        self.assertEqual(lines, (self.root / "URIs.txt").read_text().splitlines())
        for line in lines:
            uri = urlsplit(line)
            self.assertEqual((uri.scheme, uri.netloc), ("otpauth", "totp"))
            self.assertEqual(unquote(uri.path), "/A&B: Co:user@x:y / ☃")
            self.assertEqual(parse_qs(uri.query)["issuer"], ["A&B: Co"])
        self.assertNotEqual(lines[0], lines[1])

    def test_twofas_schema_four_preserves_parameters(self):
        self.first.update(digits=8, algorithm="SHA256", period=45)
        self.export("2FA", self.first, self.second)
        data = json.loads((self.root / "twofas_backup.2fas").read_text(encoding="utf-8"))
        self.assertEqual(data["schemaVersion"], 4)
        self.assertEqual(set(data), {"services", "groups", "updatedAt", "schemaVersion",
                                     "appVersionCode", "appVersionName", "appOrigin", "account",
                                     "servicesEncrypted", "reference"})
        self.assertEqual(len(data["services"]), 2)
        self.assertEqual([item["order"]["position"] for item in data["services"]], [0, 1])
        first = data["services"][0]
        self.assertEqual((first["secret"], first["otp"]["account"], first["otp"]["issuer"]),
                         (self.first["decrypted_seed"], self.first["name"], self.first["issuer"]))
        self.assertEqual((first["otp"]["digits"], first["otp"]["algorithm"], first["otp"]["period"]),
                         (8, "SHA256", 45))
        self.assertEqual(first["otp"]["tokenType"], "TOTP")
        self.assertEqual(set(first), {"name", "secret", "updatedAt", "type", "serviceTypeID",
                                      "otp", "order", "badge", "icon", "groupId"})
        self.assertEqual(parse_qs(urlsplit(first["otp"]["link"]).query)["secret"],
                         [first["secret"]])

    def test_duplicate_secret_rejected_before_files(self):
        duplicate = dict(self.first, unique_id="another", name="another label")
        with self.assertRaises(decrypt.CredentialError):
            self.export("2FA", self.first, duplicate)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_invalid_entry_rejects_entire_batch(self):
        for change in ({"decrypted_seed": "Decryption failed"}, {"token_type": "hotp"},
                       {"digits": 9}, {"period": 0}, {"algorithm": "MD5"}):
            with self.subTest(change=change):
                bad = dict(self.second, **change)
                with self.assertRaises(decrypt.CredentialError):
                    self.export("Aegis", self.first, bad)
                self.assertEqual(list(self.root.iterdir()), [])

    def test_proton_v1_shape_and_exact_variant(self):
        self.export("Proton Authenticator", self.first)
        data = json.loads((self.root / "proton_authenticator.json").read_text())
        self.assertEqual(data["version"], 1)
        self.assertEqual(len(data["entries"]), 1)
        entry = data["entries"][0]
        self.assertEqual(entry["content"]["entry_type"], "Totp")
        self.assertEqual(entry["content"]["name"], self.first["name"])
        self.assertEqual(parse_qs(urlsplit(entry["content"]["uri"]).query)["secret"],
                         [self.first["decrypted_seed"]])
        self.assertIsNone(entry["note"])
        project = json.loads((self.root / "URIs.json").read_text())
        self.assertEqual(set(project), {"URIs"})
        self.assertNotIn("entries", project)
        self.assertNotIn("services", project)


if __name__ == "__main__":
    unittest.main()
