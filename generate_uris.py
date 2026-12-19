"""Build OTP URI exports only from validated decrypted credentials."""
import json
import os
import urllib.parse
import uuid

from decrypt import CredentialError, _base32_secret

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
    if token["token_type"] != "totp":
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


def convert_to_uris(json_data, app_choice):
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
    uris, names, identifiers = [], [], set()
    for index, token in enumerate(tokens, 1):
        try:
            token = _validated_token(token)
            identifier = token["unique_id"]
            if not isinstance(identifier, str) or not identifier or identifier in identifiers:
                raise CredentialError("invalid or duplicate unique_id")
            identifiers.add(identifier)
            uris.append(_uri(token))
            names.append(token["name"])
        except CredentialError as error:
            print(f"Credential {index} rejected: {error}")
            raise CredentialError("URI batch rejected") from None
    return uris, names


def extract_uri_name(uri):
    parsed = urllib.parse.urlsplit(uri)
    if parsed.scheme != "otpauth" or parsed.netloc != "totp":
        raise CredentialError("invalid URI")
    label = parsed.path.removeprefix("/")
    return urllib.parse.unquote(label.split(":", 1)[-1])


def handle_uri_generation(json_data, app_choice, output_filename):
    uris, names = convert_to_uris(json_data, app_choice)
    items = sorted(({"name": name, "uri": uri} for name, uri in zip(names, uris)),
                   key=lambda item: item["name"].casefold())
    result = {"URIs": items}
    with open(output_filename + ".json", "w", encoding="utf-8") as output:
        json.dump(result, output, indent=4)
    with open(output_filename + ".txt", "w", encoding="utf-8") as output:
        output.writelines(item["uri"] + "\n" for item in items)
    if app_choice == "Proton Authenticator":
        proton = {"version": 1, "entries": [
            {"id": str(uuid.uuid4()), "content": {"uri": item["uri"],
             "entry_type": "Totp", "name": item["name"]}, "note": None} for item in items]}
        with open("proton_authenticator.json", "w", encoding="utf-8") as output:
            json.dump(proton, output, indent=4)
    print(f"Generated {len(items)} validated URIs")


def main():
    try:
        choice = get_app_choice()
        with open("decrypted_tokens.json", encoding="utf-8") as source:
            handle_uri_generation(source.read(), choice, "URIs")
        return 0
    except (OSError, CredentialError) as error:
        for path in ("URIs.json", "URIs.txt", "proton_authenticator.json"):
            if os.path.exists(path):
                os.remove(path)
        print("URI generation failed")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
