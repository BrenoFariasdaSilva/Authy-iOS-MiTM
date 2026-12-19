"""Validate Authy authenticator tokens before writing any decrypted credentials."""
import base64
import binascii
import json
import os
import re
from dataclasses import dataclass
from getpass import getpass
import warnings
from getpass import GetPassWarning

from cryptography.hazmat.primitives import hashes, padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from secret_files import output_dir, write_batch


class CredentialError(ValueError):
    """A safe, secret-free description of an invalid credential."""


@dataclass(frozen=True)
class Credential:
    unique_id: str
    name: str
    issuer: str
    secret: str
    digits: int
    algorithm: str
    period: int

    def as_dict(self):
        return {"unique_id": self.unique_id, "name": self.name,
                "issuer": self.issuer, "decrypted_seed": self.secret,
                "digits": self.digits, "algorithm": self.algorithm,
                "period": self.period, "token_type": "totp"}


def _base32_secret(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Z2-7]+(?:={1,6})?", value):
        raise CredentialError("invalid Base32 seed")
    try:
        raw = base64.b32decode(value + "=" * (-len(value) % 8), casefold=False)
    except (binascii.Error, ValueError):
        raise CredentialError("invalid Base32 seed") from None
    if len(raw) < 10 or base64.b32encode(raw).decode().rstrip("=") != value.rstrip("="):
        raise CredentialError("invalid Base32 seed")
    return base64.b32encode(raw).decode().rstrip("=")


def decode_decrypted_seed(raw, representation="base32"):
    """Decode only an explicitly identified representation; raw bytes require an explicit marker."""
    if representation == "raw":
        if not isinstance(raw, bytes) or len(raw) < 10:
            raise CredentialError("invalid raw seed")
        return base64.b32encode(raw).decode().rstrip("=")
    if representation != "base32" or not isinstance(raw, bytes):
        raise CredentialError("unsupported seed representation")
    try:
        return _base32_secret(raw.decode("ascii"))
    except UnicodeDecodeError:
        raise CredentialError("undecodable seed") from None


def decrypt_token(kdf_rounds, encrypted_seed_b64, salt, passphrase, unique_iv,
                  representation="base32"):
    """Return a validated Base32 seed or raise CredentialError."""
    if type(kdf_rounds) is not int or not 1 <= kdf_rounds <= 10_000_000:
        raise CredentialError("invalid KDF iterations")
    if not isinstance(salt, str) or not salt or not isinstance(passphrase, str):
        raise CredentialError("invalid KDF input")
    if not isinstance(encrypted_seed_b64, str) or not encrypted_seed_b64:
        raise CredentialError("invalid ciphertext")
    try:
        encrypted = base64.b64decode(encrypted_seed_b64, validate=True)
    except (binascii.Error, ValueError):
        raise CredentialError("invalid ciphertext") from None
    if not encrypted or len(encrypted) % 16:
        raise CredentialError("invalid ciphertext length")
    # Authy's captured authenticator schema uses null for the legacy zero IV.
    if unique_iv is None:
        unique_iv = "00" * 16
    if not isinstance(unique_iv, str) or not re.fullmatch(r"[0-9a-fA-F]{32}", unique_iv):
        raise CredentialError("invalid IV")
    key = PBKDF2HMAC(algorithm=hashes.SHA1(), length=32,
                     salt=salt.encode(), iterations=kdf_rounds).derive(passphrase.encode())
    padded = Cipher(algorithms.AES(key), modes.CBC(bytes.fromhex(unique_iv))).decryptor()
    decrypted = padded.update(encrypted) + padded.finalize()
    try:
        unpadder = padding.PKCS7(128).unpadder()
        raw = unpadder.update(decrypted) + unpadder.finalize()
    except ValueError:
        raise CredentialError("invalid padding or backup password") from None
    return decode_decrypted_seed(raw, representation)


def validate_token(token, password):
    if not isinstance(token, dict):
        raise CredentialError("invalid token schema")
    for field in ("unique_id", "name", "account_type", "encrypted_seed", "salt", "key_derivation_iterations", "digits", "unique_iv"):
        if field not in token:
            raise CredentialError(f"missing {field}")
    for field in ("unique_id", "name"):
        if not isinstance(token[field], str) or not token[field].strip():
            raise CredentialError(f"invalid {field}")
    if not isinstance(token["account_type"], str) or not token["account_type"].strip():
        raise CredentialError("invalid account_type")
    issuer = token.get("issuer", "")
    if not isinstance(issuer, str) or any(c in issuer for c in "\r\n\x00"):
        raise CredentialError("invalid issuer")
    if any(c in token["name"] for c in "\r\n\x00"):
        raise CredentialError("invalid name")
    if token.get("token_type", "totp") != "totp" or token.get("type", "totp") != "totp":
        raise CredentialError("unsupported token type")
    digits = token["digits"]
    if type(digits) is not int or not 6 <= digits <= 8:
        raise CredentialError("invalid digits")
    algorithm = token.get("algorithm")
    period = token.get("period")
    # Captured authenticator_tokens lack both fields. The existing 6-digit
    # authenticator flow uses SHA1/30; other cases require explicit metadata.
    if algorithm is None and period is None and digits == 6:
        algorithm, period = "SHA1", 30
    if algorithm not in ("SHA1", "SHA256", "SHA512"):
        raise CredentialError("missing or unsupported algorithm")
    if type(period) is not int or not 1 <= period <= 3600:
        raise CredentialError("missing or invalid period")
    secret = decrypt_token(token["key_derivation_iterations"], token["encrypted_seed"],
                           token["salt"], password, token.get("unique_iv"),
                           token.get("seed_encoding", "base32"))
    return Credential(token["unique_id"], token["name"], issuer, secret,
                      digits, algorithm, period)


def decrypt_all_tokens(tokens, backup_password):
    if not isinstance(tokens, list) or not tokens:
        raise CredentialError("invalid authenticator_tokens list")
    credentials, failures, seen = [], [], set()
    for index, token in enumerate(tokens):
        identifier = str(index + 1)
        try:
            credential = validate_token(token, backup_password)
            if credential.unique_id in seen:
                raise CredentialError("duplicate unique_id")
            seen.add(credential.unique_id)
            credentials.append(credential)
        except CredentialError as error:
            failures.append((identifier, str(error)))
    if failures:
        print(f"Credential validation failed: {len(failures)} of {len(tokens)} entries")
        for identifier, reason in failures:
            print(f"  {identifier}: {reason}")
        raise CredentialError("credential batch rejected")
    return [credential.as_dict() for credential in credentials]


def process_authenticator_data(input_file, output_file, backup_password):
    try:
        with open(input_file, encoding="utf-8") as source:
            data = json.load(source)
        if not isinstance(data, dict):
            raise CredentialError("invalid input schema")
        credentials = decrypt_all_tokens(data.get("authenticator_tokens"), backup_password)
        payload = json.dumps({"message": "success", "success": True,
                              "decrypted_authenticator_tokens": credentials}, indent=4).encode()
        write_batch(os.path.dirname(os.path.abspath(output_file)),
                    {os.path.basename(output_file): payload})
    except (OSError, ValueError, json.JSONDecodeError, CredentialError) as error:
        if isinstance(error, CredentialError) and str(error) == "credential batch rejected":
            raise
        raise CredentialError("input or output validation failed") from None


def main():
    import argparse
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--input", default=os.getenv("AUTHY_INPUT"))
    parser.add_argument("--output-dir", default=os.getenv("AUTHY_OUTPUT_DIR"))
    args = parser.parse_args()
    try:
        if not args.input:
            raise ValueError("capture path required")
        password = os.getenv("BACKUP_PASSWORD")
        if not password:
            with warnings.catch_warnings():
                warnings.simplefilter("error", GetPassWarning)
                password = getpass("Backup password: ")
        directory = output_dir(args.output_dir)
        process_authenticator_data(args.input, directory / "decrypted_tokens.json", password)
    except (CredentialError, OSError, ValueError, GetPassWarning, EOFError):
        print("Decryption failed; no existing export was changed")
        return 1
    print(f"Validated credentials written to {directory / 'decrypted_tokens.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
