"""Build OTP URI exports only from validated decrypted credentials."""
import argparse
import json
import os
import urllib.parse
import uuid
import time

from decrypt import CredentialError, _base32_secret
from offline_totp import compare_entry
from secret_files import output_dir, write_batch

APPS = ("2FA", "Aegis", "Google Authenticator", "Microsoft Authenticator", "Proton Authenticator")


def get_app_choice():
    for number, app in enumerate(APPS, 1):
        print(f"{number}. {app}")
    while True:
        try:
            choice = int(input("Choose an app: "))
            if not 1 <= choice <= len(APPS):
                raise ValueError
            return APPS[choice - 1]
        except (ValueError, IndexError):
            print("Invalid choice")


def _validated_token(token):
    if not isinstance(token, dict):
        raise CredentialError("invalid credential")
    for field in ("unique_id", "name", "issuer", "decrypted_seed", "digits", "algorithm", "period", "token_type"):
        if field not in token:
            raise CredentialError(f"missing {field}")
    if token["token_type"] != "totp" or token.get("type", "totp") != "totp":
        raise CredentialError("unsupported token type")
    if not isinstance(token["name"], str) or not token["name"].strip() or any(c in token["name"] for c in "\r\n\x00"):
        raise CredentialError("invalid name")
    if not isinstance(token["issuer"], str) or any(c in token["issuer"] for c in "\r\n\x00"):
        raise CredentialError("invalid issuer")
    if type(token["digits"]) is not int or not 6 <= token["digits"] <= 8:
        raise CredentialError("invalid digits")
    if token["algorithm"] not in ("SHA1", "SHA256", "SHA512"):
        raise CredentialError("invalid algorithm")
    if type(token["period"]) is not int or not 1 <= token["period"] <= 3600:
        raise CredentialError("invalid period")
    _base32_secret(token["decrypted_seed"])
    return token


def _uri(token):
    # Encode issuer and account separately so a literal colon within either
    # component cannot become the label separator.
    issuer, name = token["issuer"], token["name"]
    label = f"{urllib.parse.quote(issuer, safe='')}:{urllib.parse.quote(name, safe='')}" if issuer else urllib.parse.quote(name, safe="")
    query = urllib.parse.urlencode({"secret": token["decrypted_seed"],
                                    "issuer": issuer, "algorithm": token["algorithm"],
                                    "digits": token["digits"], "period": token["period"]},
                                   quote_via=urllib.parse.quote)
    return f"otpauth://totp/{label}?{query}"


def _validated_batch(json_data, app_choice):
    if app_choice not in APPS:
        raise CredentialError("unsupported app")
    try:
        data = json.loads(json_data) if isinstance(json_data, str) else json_data
    except (ValueError, TypeError):
        raise CredentialError("invalid decrypted input") from None
    if not isinstance(data, dict) or data.get("success") is not True:
        raise CredentialError("unvalidated decrypted input")
    tokens = data.get("decrypted_authenticator_tokens")
    if not isinstance(tokens, list) or not tokens:
        raise CredentialError("empty credential batch")
    identifiers = set()
    for index, token in enumerate(tokens, 1):
        try:
            token = _validated_token(token)
            identifier = token["unique_id"]
            if not isinstance(identifier, str) or not identifier or identifier in identifiers:
                raise CredentialError("invalid or duplicate unique_id")
            identifiers.add(identifier)
        except CredentialError as error:
            print(f"Credential {index} rejected: {error}")
            raise CredentialError("URI batch rejected") from None
    return tokens


def convert_to_uris(json_data, app_choice):
    tokens = _validated_batch(json_data, app_choice)
    return [_uri(token) for token in tokens], [token["name"] for token in tokens]


def extract_uri_name(uri):
    parsed = urllib.parse.urlsplit(uri)
    if parsed.scheme != "otpauth" or parsed.netloc != "totp":
        raise CredentialError("invalid URI")
    label = parsed.path.removeprefix("/")
    return urllib.parse.unquote(label.split(":", 1)[-1])


def handle_uri_generation(json_data, app_choice, output_filename, *, verify=False):
    tokens = _validated_batch(json_data, app_choice)
    if app_choice == "2FA":
        # The 2FAS importer filters entries whose secret is already present.
        # A repeated secret in this batch would therefore silently lose an account.
        secrets = [token["decrypted_seed"].upper() for token in tokens]
        if len(secrets) != len(set(secrets)):
            raise CredentialError("2FAS export rejected: duplicate secret would be skipped")
    if verify:
        print("Offline comparison only. Check automatic clock sync. "
              "Entries follow decrypted file order. Export includes unverified entries. "
              "Retry if close to a refresh. Keep Authy until each entry matches.")
    statuses = []
    for index, token in enumerate(tokens, 1):
        print(f"Entry {index}: structurally valid")
        status = compare_entry(token) if verify else "not checked, unverified"
        statuses.append(status)
        print(f"Entry {index}: {status}")
    items = sorted(({"name": token["name"], "uri": _uri(token)} for token in tokens),
                   key=lambda item: item["name"].casefold())
    result = {"URIs": items}
    files = {os.path.basename(output_filename) + ".json": json.dumps(result, indent=4).encode(),
             os.path.basename(output_filename) + ".txt": "".join(item["uri"] + "\n" for item in items).encode()}
    if app_choice == "Aegis":
        files["aegis_uris.txt"] = files[os.path.basename(output_filename) + ".txt"]
    if app_choice == "2FA":
        now = int(time.time() * 1000)
        services = []
        for position, token in enumerate(tokens):
            services.append({"name": token["issuer"] or token["name"],
                             "secret": token["decrypted_seed"], "updatedAt": now,
                             "type": None, "serviceTypeID": None,
                             "otp": {"link": _uri(token), "label": token["name"],
                                     "account": token["name"], "issuer": token["issuer"],
                                     "digits": token["digits"], "period": token["period"],
                                     "algorithm": token["algorithm"], "counter": None,
                                     "tokenType": "TOTP", "source": "manual"},
                             "order": {"position": position}, "badge": None,
                             "icon": None, "groupId": None})
        backup = {"services": services, "groups": [], "updatedAt": now,
                  "schemaVersion": 4, "appVersionCode": 0,
                  "appVersionName": "Authy-iOS-MiTM", "appOrigin": "android",
                  "account": None, "servicesEncrypted": None, "reference": None}
        files["twofas_backup.2fas"] = json.dumps(backup, ensure_ascii=False, indent=2).encode()
    if app_choice == "Proton Authenticator":
        proton = {"version": 1, "entries": [
            {"id": str(uuid.uuid4()), "content": {"uri": item["uri"],
             "entry_type": "Totp", "name": item["name"]}, "note": None} for item in items]}
        files["proton_authenticator.json"] = json.dumps(proton, indent=4).encode()
    write_batch(os.path.dirname(os.path.abspath(output_filename)), files)
    print(f"Generated {len(items)} structurally valid URIs")
    print(f"{app_choice}: successful={len(items)} unsupported=0 skipped=0")
    return statuses


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description="Export validated TOTP credentials.")
    parser.add_argument("--verify", action="store_true",
                        help="optionally compare each entry with Authy offline before export")
    parser.add_argument("--output-dir", default=os.getenv("AUTHY_OUTPUT_DIR"))
    parser.add_argument("--input")
    args = parser.parse_args()
    try:
        if not args.output_dir:
            raise ValueError("output directory required")
        choice = get_app_choice()
        directory = output_dir(args.output_dir)
        with open(args.input or directory / "decrypted_tokens.json", encoding="utf-8") as source:
            handle_uri_generation(source.read(), choice, str(directory / "URIs"), verify=args.verify)
        print(f"Exports written to {directory}")
        return 0
    except (OSError, ValueError, CredentialError):
        print("URI generation failed")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
