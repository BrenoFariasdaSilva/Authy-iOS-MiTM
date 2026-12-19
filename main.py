"""Unified local CLI for validating and exporting captured TOTP credentials."""
import argparse
import importlib.util
import json
import os
import sys
import warnings
from getpass import GetPassWarning, getpass
from pathlib import Path

from secret_files import output_dir
TARGETS = ("2FA", "Aegis", "Google Authenticator", "Microsoft Authenticator", "Proton Authenticator")

VERBOSE = False  # Kept for callers of the previous entry point.


class MigrationError(Exception):
    pass


def verify_filepath_exists(filepath):
    """Compatibility helper for callers of the previous entry point."""
    return Path(filepath).exists()


def capture_shape(path):
    """Check the outer capture schema without displaying token material."""
    with open(path, encoding="utf-8") as source:
        data = json.load(source)
    if not isinstance(data, dict) or not isinstance(data.get("authenticator_tokens"), list) or not data["authenticator_tokens"]:
        raise MigrationError("Invalid capture shape")
    for entry in data["authenticator_tokens"]:
        if not isinstance(entry, dict) or not all(field in entry for field in (
                "unique_id", "name", "account_type", "encrypted_seed", "salt",
                "key_derivation_iterations", "digits", "unique_iv")):
            raise MigrationError("Invalid capture shape")
    return len(data["authenticator_tokens"])


def check(path):
    missing = [name for name in ("cryptography", "qrcode", "PIL", "tqdm")
               if importlib.util.find_spec(name) is None]
    if missing:
        raise MigrationError("Missing dependencies: " + ", ".join(missing))
    count = capture_shape(path)
    print(f"Preflight passed: {count} capture entries have required fields; credentials were not decrypted")


def read_password():
    password = os.getenv("BACKUP_PASSWORD")
    if password:
        return password
    if not sys.stdin.isatty():
        raise MigrationError("Set BACKUP_PASSWORD in the process environment or run in a terminal")
    with warnings.catch_warnings():
        warnings.simplefilter("error", GetPassWarning)
        password = getpass("Backup password: ")
    if not password:
        raise MigrationError("Backup password required")
    return password


def decrypted_data(path):
    with open(path, encoding="utf-8") as source:
        return json.load(source)


def decrypt_capture(path, directory):
    from decrypt import process_authenticator_data
    destination = directory / "decrypted_tokens.json"
    process_authenticator_data(path, destination, read_password())
    print("Decryption completed")
    return destination


def export_credentials(path, directory, target, qr=False, verify=False):
    from generate_uris import APPS, handle_uri_generation
    if target not in APPS:
        raise MigrationError("Unsupported target; see --help for available targets")
    data = decrypted_data(path)
    statuses = handle_uri_generation(data, target, str(directory / "URIs"), verify=verify)
    if any("hidden input unavailable" in status for status in statuses):
        raise MigrationError("Verification prompt unavailable")
    if qr:
        from generate_qr_codes import generate_qr_codes_for_uris
        uris = decrypted_data(directory / "URIs.json")
        generate_qr_codes_for_uris(uris, directory / "Generated QR Codes")
        print("QR images generated locally; they contain reusable secrets")
    print("Export completed")


def verify_credentials(path):
    from generate_uris import _validated_batch
    from offline_totp import compare_entry
    tokens = _validated_batch(decrypted_data(path), "2FA")
    print("Offline comparison: check clock sync and keep Authy until each entry matches")
    for index, token in enumerate(tokens, 1):
        status = compare_entry(token)
        print(f"Entry {index}: {status}")
        if "hidden input unavailable" in status:
            raise MigrationError("Verification prompt unavailable")


def prompt(text):
    try:
        return input(text).strip()
    except (EOFError, KeyboardInterrupt):
        raise MigrationError("Prompt cancelled") from None


def interactive():
    APPS = TARGETS
    print("Authy migration: local exports contain reusable secrets")
    path = os.getenv("AUTHY_INPUT") or prompt("Path to encrypted capture JSON: ")
    if not path:
        raise MigrationError("Capture path required")
    directory = output_dir(os.getenv("AUTHY_OUTPUT_DIR"))
    print(f"Private export directory: {directory}")
    check(path)
    destination = decrypt_capture(path, directory)
    for index, name in enumerate(APPS, 1):
        print(f"{index}. {name}")
    choice = prompt("Choose target number: ")
    if not choice.isdigit() or not 1 <= int(choice) <= len(APPS):
        raise MigrationError("Unsupported target")
    export_credentials(destination, directory, APPS[int(choice) - 1])
    answer = prompt("QR images contain reusable secrets. Generate locally? (y/N): ").lower()
    if answer in ("y", "yes"):
        from generate_qr_codes import generate_qr_codes_for_uris
        generate_qr_codes_for_uris(decrypted_data(directory / "URIs.json"), directory / "Generated QR Codes")
        print("QR images generated locally; they contain reusable secrets")
    elif answer not in ("", "n", "no"):
        raise MigrationError("Invalid QR choice")
    print("Migration completed")


def parser():
    result = argparse.ArgumentParser(description="Validate, decrypt, export, or verify captured TOTP credentials", allow_abbrev=False)
    modes = result.add_subparsers(dest="mode")
    for name in ("check", "decrypt", "export", "verify"):
        mode = modes.add_parser(name, allow_abbrev=False)
        mode.add_argument("--input", required=True, help="capture JSON for check/decrypt; decrypted JSON for export/verify")
        if name in ("decrypt", "export"):
            mode.add_argument("--output-dir", required=True, help="private directory for new files (mode 0700 on POSIX)")
        if name == "export":
            mode.add_argument("--target", required=True, choices=TARGETS)
            mode.add_argument("--qr", action="store_true", help="generate local QR images containing reusable secrets")
            mode.add_argument("--verify", action="store_true", help="compare entries interactively before export")
    return result


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if args.mode is None:
            interactive()
        elif args.mode == "check":
            check(args.input)
        elif args.mode == "decrypt":
            decrypt_capture(args.input, output_dir(args.output_dir))
        elif args.mode == "export":
            export_credentials(args.input, output_dir(args.output_dir), args.target, args.qr, args.verify)
        elif args.mode == "verify":
            verify_credentials(args.input)
        return 0
    except (MigrationError, OSError, ValueError, EOFError, KeyboardInterrupt, GetPassWarning):
        # Error details may include paths or sensitive data from lower layers.
        print("Migration failed; check input, credentials, prompts, and private output", file=sys.stderr)
        return 1
    except Exception as error:
        from decrypt import CredentialError
        if isinstance(error, CredentialError):
            print("Migration failed; credential or export validation rejected", file=sys.stderr)
            return 1
        raise


if __name__ == "__main__":
    raise SystemExit(main())
