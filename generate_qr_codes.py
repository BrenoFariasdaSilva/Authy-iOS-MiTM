"""Render validated OTP URI exports as QR codes."""
import json
import io
import os
import re
import urllib.parse

import qrcode
from tqdm import tqdm

from decrypt import CredentialError, _base32_secret
from secret_files import output_dir, write_batch


def read_uris_file(input_file):
    with open(input_file, encoding="utf-8") as source:
        return json.load(source)


def validate_uris_data(data, input_file="URIs.json"):
    if not isinstance(data, dict) or not isinstance(data.get("URIs"), list) or not data["URIs"]:
        raise CredentialError("invalid URI batch")
    for item in data["URIs"]:
        if not isinstance(item, dict) or not isinstance(item.get("name"), str):
            raise CredentialError("invalid URI entry")
        uri = item.get("uri")
        if not isinstance(uri, str):
            raise CredentialError("invalid URI entry")
        parsed = urllib.parse.urlsplit(uri)
        if parsed.scheme != "otpauth" or parsed.netloc != "totp" or not parsed.path.startswith("/"):
            raise CredentialError("invalid URI")
        params = urllib.parse.parse_qs(parsed.query, strict_parsing=True, keep_blank_values=True)
        if set(params) != {"secret", "issuer", "algorithm", "digits", "period"}:
            raise CredentialError("invalid URI parameters")
        try:
            _base32_secret(params["secret"][0])
            digits, period = int(params["digits"][0]), int(params["period"][0])
        except (ValueError, IndexError):
            raise CredentialError("invalid URI parameters") from None
        if len(params["secret"]) != 1 or params["algorithm"] not in (["SHA1"], ["SHA256"], ["SHA512"]) or not 6 <= digits <= 8 or not 1 <= period <= 3600:
            raise CredentialError("invalid URI parameters")
        if urllib.parse.unquote(parsed.path[1:].split(":", 1)[-1]) != item["name"]:
            raise CredentialError("URI label mismatch")
    return True


def sanitize_filename(name):
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', name).rstrip(". ") or "credential"


def generate_qr_codes_for_uris(data, folder_name):
    validate_uris_data(data)
    directory = output_dir(folder_name)
    files = {}
    for index, item in enumerate(tqdm(data["URIs"], desc="Generating QR Codes", unit="QR"), 1):
        filename = f"{index:04d}_{sanitize_filename(item['name'])}.png"
        image = io.BytesIO()
        qrcode.make(item["uri"]).save(image, format="PNG")
        files[filename] = image.getvalue()
    write_batch(directory, files)


def main():
    import argparse
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--generate", action="store_true", help="explicitly generate reusable-secret QR images")
    parser.add_argument("--output-dir", default=os.getenv("AUTHY_OUTPUT_DIR"))
    parser.add_argument("--input")
    args = parser.parse_args()
    if not args.generate:
        print("QR images contain reusable secrets. Pass --generate to create them locally.")
        return 1
    try:
        if not args.output_dir:
            raise ValueError("output directory required")
        directory = output_dir(args.output_dir)
        data = read_uris_file(args.input or directory / "URIs.json")
        validate_uris_data(data)
        generate_qr_codes_for_uris(data, directory / "Generated QR Codes")
        print(f"QR images contain reusable secrets. Generated locally in {directory / 'Generated QR Codes'}")
        return 0
    except (OSError, ValueError, CredentialError):
        print("QR generation failed")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
