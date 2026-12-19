import base64
import contextlib
import getpass
import io
import json
import os
import tempfile
import unittest
import warnings
from unittest.mock import patch

import generate_uris
import offline_totp
from decrypt import CredentialError


def entry(size=20, **overrides):
    # Public RFC 6238 Appendix B test material, generated only in memory.
    key = bytes(48 + (i + 1) % 10 for i in range(size))
    token = dict(unique_id="a", name="Example", issuer="Test", token_type="totp",
                 decrypted_seed=base64.b32encode(key).decode().rstrip("="),
                 digits=8, algorithm="SHA1", period=30)
    return dict(token, **overrides)


class OfflineTests(unittest.TestCase):
    class Terminal:
        def isatty(self):
            return True

    def test_rfc6238_appendix_b(self):
        for algorithm, size, expected in [
            ("SHA1", 20, ("94287082", "07081804", "65353130")),
            ("SHA256", 32, ("46119246", "68084774", "77737706")),
            ("SHA512", 64, ("90693936", "25091201", "47863826")),
        ]:
            for timestamp, code in zip((59, 1111111109, 20000000000), expected):
                with self.subTest(algorithm=algorithm, timestamp=timestamp):
                    self.assertTrue(offline_totp._totp(entry(size, algorithm=algorithm), timestamp) == code)

    def test_custom_period_and_digits(self):
        for digits in (6, 7, 8):
            for period in (1, 45, 3600):
                token = entry(period=period, digits=digits)
                self.assertTrue(offline_totp._totp(token, period - 1) == "84755224"[-digits:])
                self.assertTrue(offline_totp._totp(token, period) == "94287082"[-digits:])

    def export(self, tokens, responses=(), times=(), verify=True):
        data = {"success": True, "decrypted_authenticator_tokens": tokens}
        log = io.StringIO()
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(log), \
                contextlib.redirect_stderr(log), patch("offline_totp.sys.stdin", self.Terminal()), \
                patch("getpass.getpass", side_effect=responses) as read, \
                patch("offline_totp.time.time", side_effect=times):
            path = os.path.join(folder, "export")
            generate_uris.handle_uri_generation(data, "Aegis", path, verify=verify)
            if not verify:
                read.assert_not_called()
            self.assertEqual(sorted(os.listdir(folder)), ["aegis_uris.txt", "export.json", "export.txt"])
            with open(path + ".json") as source:
                result = json.load(source)
            self.assertEqual(len(result["URIs"]), len(tokens))
            for item in result["URIs"]:
                self.assertEqual(set(item), {"name", "uri"})
            for suffix in (".json", ".txt"):
                with open(path + suffix) as source:
                    content = source.read()
                for value in responses:
                    if isinstance(value, str) and len(value) > 1:
                        self.assertFalse(value in content)
        for secret in [tokens[0]["decrypted_seed"], "94287082", *responses]:
            if isinstance(secret, str) and len(secret) > 1:
                self.assertFalse(secret in log.getvalue())
        return log.getvalue()

    def test_opt_in_is_per_entry_and_redacted(self):
        tokens = [entry(unique_id=str(i)) for i in range(3)]
        log = self.export(tokens, ["y", "94287082", "y", "12345678", ""], [32, 38, 40, 45])
        self.assertIn("Entry 1: locally generated, manually matched", log)
        self.assertIn("Entry 2: locally generated, mismatched, unverified", log)
        self.assertIn("Entry 3: not checked, unverified", log)
        self.assertEqual(log.count("manually matched"), 1)

    def test_structurally_valid_wrong_key(self):
        log = self.export([entry(size=21)], ["y", "94287082"], [33, 38])
        self.assertIn("structurally valid", log)
        self.assertIn("mismatched, unverified", log)

    def test_default_is_unverified(self):
        log = self.export([entry()], verify=False)
        self.assertIn("structurally valid", log)
        self.assertIn("not checked, unverified", log)

    def test_window_and_clock_changes(self):
        for start, end in [(-15, -10), (28, 35), (32, 59), (30, 31), (39, 35)]:
            log = self.export([entry()], ["y", "94287082"], [start, end])
            self.assertIn("inconclusive", log)
            self.assertNotIn("matched", log)
        self.assertIn("too short", self.export([entry(period=4)]))

    def test_invalid_input(self):
        for value in ("", "123", "1234567 ", "１２３４５６７８", "abcdefgh"):
            self.assertIn("invalid input", self.export([entry()], ["y", value], [33, 38]))

    def test_no_echo_fallback(self):
        def fallback(prompt):
            warnings.warn("Cannot hide input", getpass.GetPassWarning)
            self.fail("continued after warning")

        with patch("offline_totp.sys.stdin", self.Terminal()), \
             patch("getpass.getpass", side_effect=fallback), contextlib.redirect_stdout(io.StringIO()):
            self.assertIn("hidden input unavailable", offline_totp.compare_entry(entry()))

    def test_redirected_input_never_opens_hidden_prompt(self):
        class RedirectedInput:
            def isatty(self):
                return False

        with patch("offline_totp.sys.stdin", RedirectedInput()), \
             patch("getpass.getpass") as prompt, contextlib.redirect_stdout(io.StringIO()):
            self.assertIn("hidden input unavailable", offline_totp.compare_entry(entry()))
        prompt.assert_not_called()

    def test_reject_batch_before_prompt(self):
        for change in (dict(token_type="hotp"), dict(type="hotp"), dict(period=0),
                       dict(algorithm="MD5"), dict(digits=9), dict(decrypted_seed="!")):
            with self.assertRaises(CredentialError):
                self.export([entry(), entry(unique_id="b", **change)])
