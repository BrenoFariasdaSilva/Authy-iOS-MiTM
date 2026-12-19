# Authy iOS MiTM

This fork of [AlexTech01's project](https://github.com/AlexTech01/Authy-iOS-MiTM) provides local tools for moving **backed-up Authy authenticator TOTP accounts**. The stages are distinct: capture an **encrypted** Authy response with mitmproxy, decrypt it **locally** with the backup password, validate the credentials, export a destination-specific file or QR images, then compare fresh codes before relying on the destination.

**Capture is uncertain.** No current Authy/iOS combination was tested with a real account for this guide. Current versions may prevent interception, and there is no guarantee of bypassing app integrity checks. See the [compatibility matrix](#compatibility-and-imports) for what was actually checked.

## First run

### Prerequisites

- A computer with Python **3.12 or 3.13**, `pip`, and [mitmproxy](https://docs.mitmproxy.org/stable/overview/installation/). Python 3.12 on macOS was checked locally on 2026-12-19. Synthetic tests also run on Python 3.12/3.13 and Ubuntu, macOS and Windows in [CI](.github/workflows/tests.yml); they do not test capture or app imports. `make` is optional.
- An iOS device with access to the Authy account, Authy backups enabled, and the **known backup password**. Confirm a second trusted device or another recovery method works before changing an installation. Read [Twilio's backup instructions](https://help.twilio.com/articles/19753577267355-Enable-or-Disable-Backups-and-Sync-in-Authy), [multi-device guidance](https://help.twilio.com/articles/19753226891803), and [backup password limits](https://help.twilio.com/articles/19753636799131-Authy-Backups-Password-Recovery).
- A destination app or device. Keep Authy usable until every migrated account has been checked. Treat captures, decrypted JSON, URI lists, backups and QR images as sensitive.

From the repository root on macOS/Linux:

```sh
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python -m pip check
./.venv/bin/python main.py --help
```

On Windows PowerShell, use `python -m venv .venv` and `.\.venv\Scripts\python.exe` in place of `./.venv/bin/python`. Windows commands were not run locally. `make dependencies` creates `venv` and installs requirements on supported Make environments; `make run` launches the guided `main.py` flow. There is no `make venv` target. Make treats an existing `venv` directory as already built, even if its interpreter is stale; the fresh `.venv` commands above avoid that case. Use the environment's Python so `cryptography`, `qrcode`, Pillow and `tqdm` are found.

### Capture, validate, decrypt, export and verify

1. Read [capture and cleanup](#capture-and-device-cleanup) and [compatibility](#compatibility-and-imports) first. Save the full JSON response containing `authenticator_tokens` as `capture.json` in a private directory **outside this repository**. The capture is encrypted but contains account metadata.
2. Choose a new private output directory. On macOS/Linux, `mkdir -m 700 "$HOME/authy-private-export"` creates one if absent. Avoid shared or synced locations. Existing output files are never overwritten; use a fresh directory for another run.
3. Run these stages with your paths. `check` inspects required fields and dependencies without decryption. `decrypt` asks for the backup password in a masked terminal prompt. `export` validates the whole batch and writes target files. `verify` compares fresh Authy codes **offline** and writes no file:

```sh
./.venv/bin/python main.py check --input /private/path/capture.json
./.venv/bin/python main.py decrypt --input /private/path/capture.json --output-dir /private/path/export
./.venv/bin/python main.py export --input /private/path/export/decrypted_tokens.json --output-dir /private/path/export --target Aegis
./.venv/bin/python main.py verify --input /private/path/export/decrypted_tokens.json
```

Other targets are `'2FA'` (2FAS Auth), `'Proton Authenticator'`, `'Google Authenticator'` and `'Microsoft Authenticator'`. Add `--qr` to `export` only if you need **local** PNG QR images. Never send reusable `otpauth://` URIs or QR images to an online QR generator. The standalone scripts are `decrypt.py`, `generate_uris.py` and `generate_qr_codes.py`; see their `--help` output. The QR script requires `--generate`.

`check` cannot establish that the backup password or codes are correct. Successful decryption and structural validation establish a parseable file and expected seed representation, not correct account codes. A `verify` result of `locally generated, manually matched` checks one entry and time step against a fresh Authy code. `mismatched`, `inconclusive` and `not checked` mean **unverified**. Check clock sync, wait for a fresh code, preserve leading zeros, and resolve each mismatch before leaving Authy. `export --verify` compares before export, but still exports unmatched or skipped entries. The tool does not contact providers or save comparison codes.

### Synthetic demonstration (no account needed)

This uses the repository's dummy test helper and a temporary directory. Its password is intentionally public; use a masked prompt for real data. It exercises local stages only. Run after setup on macOS/Linux:

```sh
demo_dir="$(mktemp -d)"
mkdir -m 700 "$demo_dir/export"
PYTHONPATH=tests ./.venv/bin/python -c 'import json, sys; from test_credentials import token; open(sys.argv[1], "w").write(json.dumps({"authenticator_tokens": [token()]}))' "$demo_dir/capture.json"
./.venv/bin/python main.py check --input "$demo_dir/capture.json"
BACKUP_PASSWORD='synthetic password' ./.venv/bin/python main.py decrypt --input "$demo_dir/capture.json" --output-dir "$demo_dir/export"
./.venv/bin/python main.py export --input "$demo_dir/export/decrypted_tokens.json" --output-dir "$demo_dir/export" --target Aegis
```

Inspect filenames with `ls "$demo_dir/export"`; avoid printing decrypted JSON or URIs into terminal logs. Remove this **specific dummy directory** when done. For real data, protect or deliberately remove the encrypted capture and exports after confirmed import. SSDs and cloud backups may retain copies; deletion is not guaranteed secure erasure. Files are created privately where supported. On Windows, review directory ACLs.

## Compatibility and imports

**Evidence terms:** `tested` means this task ran the stated operation on the stated platform. `source-format verified` means generated shape was checked against source or documentation and synthetic tests, **without a destination-app import**. `reported by users` means an external report, not local reproduction. `unknown` means no supported validation. Local and source checks below are dated **2026-12-19**. Authy and iOS versions are **unknown** for all local checks: no live capture was attempted.

| Source Authy / iOS | Tool or destination platform | Destination import method | Export file | Verification level and date |
| --- | --- | --- | --- | --- |
| Unknown / unknown (synthetic capture) | macOS, Python 3.12 | Local `check` → `decrypt` → `export` | `decrypted_tokens.json`, `URIs.json`, `URIs.txt` | **tested** local CLI and 39 synthetic tests, 2026-12-19; no Authy or app import |
| Unknown / unknown | Android Aegis; exporter on macOS | Plaintext import, one `otpauth://` URI per line; individual QR scan is another path | `aegis_uris.txt`; optional PNGs | **source-format verified**, 2026-12-19, against [Aegis URI importer](https://github.com/beemdevelopment/Aegis/blob/d5b5246efee1fa2c0cf2466e3df87a4f8b33a2f8/app/src/main/java/com/beemdevelopment/aegis/importers/GoogleAuthUriImporter.java); app import unknown |
| Unknown / unknown | Android/iOS 2FAS; exporter on macOS | 2FAS Backup import; generated unencrypted Android schema 4 | `twofas_backup.2fas`; optional PNGs | **source-format verified**, 2026-12-19, against [2FAS schema](https://github.com/twofas/2fas-android/blob/4ad83b2b94967993db55dd36dcb2e258646eb7b6/data/services/src/main/java/com/twofasapp/data/services/domain/BackupContent.kt) and [2FAS transfer help](https://2fas.com/support/2fas-auth-mobile-app/i-want-to-move-copy-transfer-tokens-codes-between-ios-and-android/); app import unknown |
| Unknown / unknown | Proton Authenticator platform/version untested; exporter on macOS | Proton version 1 JSON format | `proton_authenticator.json`; optional PNGs | **source-format verified**, 2026-12-19, against [Proton export code](https://github.com/protonpass/proton-pass-common/blob/c566d8e0efb9b7ba29f715280d1e42c22560ebcc/proton-authenticator/src/entry/exporter.rs); app import unknown |
| Unknown / unknown | Google or Microsoft Authenticator, app/platform untested | Individual local QR scan, subject to app support; no bulk file | Optional PNGs | **unknown** destination acceptance, 2026-12-19; local QR generation has synthetic tests |
| Authy 28.1.0 / iOS unknown | iOS in upstream report | Capture failed with SSL error for one user | None | **reported by users**, [upstream issue #7](https://github.com/AlexTech01/Authy-iOS-MiTM/issues/7); report date in issue |

Every target also writes `URIs.json` and `URIs.txt`. `URIs.json` is this project's `{"URIs": [{"name": ..., "uri": ...}]}` format for local tooling, **not** a direct import file for arbitrary apps. `URIs.txt` is a one-URI-per-line list, **not** a native backup; `aegis_uris.txt` is its Aegis-oriented copy. A QR image contains a **single reusable secret**, not a bulk backup. The `.2fas` and Proton JSON files have distinct native schemas. Confirm the destination's import menu and verify each account's code after import. No destination app version was tested here.

The exporter rejects incomplete or unsupported batches. Captured six-digit authenticator entries without algorithm or period metadata are treated as SHA1/30 seconds. This is an **assumption**, not proven by the capture. Other digit lengths require explicit metadata. A 2FAS batch with duplicate secrets fails because the importer may skip them; an existing destination secret may still be skipped. See [RFC 6238](https://datatracker.ietf.org/doc/html/rfc6238) and the [Key URI format](https://github.com/google/google-authenticator/wiki/Key-Uri-Format).

## Capture and device cleanup

Install mitmproxy, then run `mitmweb --allow-hosts api.authy.com` on the computer. On the iOS device's Wi-Fi network, set **Configure Proxy → Manual** to the computer's LAN address and port `8080`. Follow [mitmproxy's iOS certificate instructions](https://docs.mitmproxy.org/stable/concepts-certificates/): visit `mitm.it` through the proxy, download and **install** the profile in **Settings → General → VPN & Device Management**, then enable **full trust** in **Settings → General → About → Certificate Trust Settings**. A downloaded but uninstalled profile is insufficient. Only trust the certificate from your own mitmproxy instance.

Authy may fetch backed-up authenticator data during registration on another permitted device. If it does, locate the JSON **response** with a nonempty `authenticator_tokens` array in mitmweb and save it privately. Do not rely on request method, size or filename alone. Do not paste a response into an issue, terminal transcript or online service. Do not repeatedly reinstall or trigger SMS and approval prompts to force capture. Preserve an active device; [Twilio's multi-device guidance](https://help.twilio.com/articles/19753226891803) describes recovery restrictions.

After the attempt, set the iOS Wi-Fi proxy to **Off**, remove the mitmproxy profile in **VPN & Device Management**, and remove/disable its trust in **Certificate Trust Settings**. Confirm ordinary network access. Scripts do not change iOS or Authy settings.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| `ModuleNotFoundError: cryptography` or another missing module | Follow [first-run installation](#first-run) and run the same environment's Python for `main.py`, then `python -m pip check`. See the [upstream missing-dependency report](https://github.com/AlexTech01/Authy-iOS-MiTM/issues/9). |
| SSL error or no HTTPS response | Check proxy address/port, mitmweb, installed profile and full trust. See [mitmproxy certificate docs](https://docs.mitmproxy.org/stable/concepts-certificates/) and the [upstream SSL report](https://github.com/AlexTech01/Authy-iOS-MiTM/issues/7). Clean up proxy settings if Authy cannot connect. |
| “Device does not meet the minimum integrity requirements” | This is a [reported Authy integrity failure](https://github.com/AlexTech01/Authy-iOS-MiTM/issues/8), not evidence of a wrong backup password. No supported bypass or guaranteed capture sequence is known. Stop retries; restore network settings and use official recovery if needed. |
| Decryption fails with invalid padding, backup password, undecodable or invalid seed | Check the **full encrypted JSON response** and current backup password. Wrong password, damaged ciphertext or an unexpected seed format can fail differently. [Twilio cannot recover a lost backup password](https://help.twilio.com/articles/19753636799131-Authy-Backups-Password-Recovery). See [upstream decoding report](https://github.com/AlexTech01/Authy-iOS-MiTM/issues/5). Do not post the capture. |
| Decryption succeeds but codes are wrong | Distinct from a wrong backup password. Check account label, clock sync, period/algorithm assumption and fresh code timing; run `verify` before import and check after import. A structurally valid seed can still be wrong. See [upstream wrong-code report](https://github.com/AlexTech01/Authy-iOS-MiTM/issues/10). Keep Authy until each account works. |
| Destination refuses `URIs.json`, loses entries or changes labels | Use its method in the [matrix](#compatibility-and-imports). Compare labels and codes. See [upstream 2FAS confusion](https://github.com/AlexTech01/Authy-iOS-MiTM/issues/1) and [Proton label report](https://github.com/AlexTech01/Authy-iOS-MiTM/issues/11). |
| Sign-in or device registration is blocked | Stop retrying, retain an active device and follow [Twilio multi-device and recovery guidance](https://help.twilio.com/articles/19753226891803). Recovery does not reset a forgotten backup password. |

## Development, provenance and license

From the repository root, run:

```sh
./.venv/bin/python -m compileall -q decrypt.py generate_uris.py generate_qr_codes.py offline_totp.py secret_files.py main.py tests
./.venv/bin/python tests/run_suite.py
git diff --check
```

The suite uses dummy credentials and covers success and failure paths without contacting Authy or destination apps. See [CI](.github/workflows/tests.yml) for its Python and OS matrix. Platform runs support the **code**, not a live capture or import. See [CONTRIBUTING.md](CONTRIBUTING.md).

This is a modified fork of [AlexTech01/Authy-iOS-MiTM](https://github.com/AlexTech01/Authy-iOS-MiTM), maintained by [BrenoFariasdaSilva](https://github.com/BrenoFariasdaSilva). This README was revised on 2026-12-19 to document verified scope and first-run safety. The project remains under the [Apache License 2.0](LICENSE); retain its notices and attribution when redistributing.
