<div align="center">

# [Authy-iOS-MiTM.](https://github.com/BrenoFariasdaSilva/Authy-iOS-MiTM) <img src="https://raw.githubusercontent.com/github/explore/main/topics/authentication/authentication.png"  width="3%" height="3%">

</div>

<div align="center">

---

A streamlined, automated, and well-documented fork of [AlexTech01's original project](https://github.com/AlexTech01) for extracting TOTP tokens from the [Authy iOS App](https://apps.apple.com/br/app/twilio-authy/id494168017) using [mitmproxy](https://www.mitmproxy.org/).

Features simplified setup, virtual environment support, improved code structure, fixed QR code generation, automated TOTP URI and QR code exports, and **Proton Authenticator compatibility**, with a unified entry point for easier execution.

**Using Authy on an older Android device?** See [Authy-MTK-Migrator](https://github.com/BrenoFariasdaSilva/Authy-MTK-Migrator), a separate offline recovery toolkit for certain compatible legacy MediaTek devices with accessible BROM/preloader and unencrypted ext2/3/4 `userdata`. Unlike the mitmproxy workflow above, its MTKClient method may recover tokens without root. It is not compatible with every Android device and cannot bypass device encryption.

---

</div>


<div align="center">

![GitHub Code Size in Bytes](https://img.shields.io/github/languages/code-size/BrenoFariasdaSilva/Authy-iOS-MiTM)
[![GitHub Stars](https://img.shields.io/github/stars/BrenoFariasdaSilva/Authy-iOS-MiTM)](https://github.com/BrenoFariasdaSilva/Authy-iOS-MiTM/stargazers)
[![GitHub Forks](https://img.shields.io/github/forks/BrenoFariasdaSilva/Authy-iOS-MiTM)](https://github.com/BrenoFariasdaSilva/Authy-iOS-MiTM/network/members)
[![GitHub Contributors](https://img.shields.io/github/contributors/BrenoFariasdaSilva/Authy-iOS-MiTM)](https://github.com/BrenoFariasdaSilva/Authy-iOS-MiTM/graphs/contributors)
[![GitHub Issues](https://img.shields.io/github/issues/BrenoFariasdaSilva/Authy-iOS-MiTM)](https://github.com/BrenoFariasdaSilva/Authy-iOS-MiTM/issues)
[![GitHub Pull Requests](https://img.shields.io/github/issues-pr/BrenoFariasdaSilva/Authy-iOS-MiTM)](https://github.com/BrenoFariasdaSilva/Authy-iOS-MiTM/pulls)
[![Merged PRs](https://img.shields.io/github/issues-search/BrenoFariasdaSilva/Authy-iOS-MiTM?query=is%3Apr%20is%3Amerged&label=merged%20PRs&color=blue)](https://github.com/BrenoFariasdaSilva/Authy-iOS-MiTM/pulls?q=is%3Apr+is%3Amerged)
![GitHub Last Commit](https://img.shields.io/github/last-commit/BrenoFariasdaSilva/Authy-iOS-MiTM)
![GitHub License](https://img.shields.io/github/license/BrenoFariasdaSilva/Authy-iOS-MiTM)
![Python](https://img.shields.io/badge/language-Python-3776AB)
![Platforms](https://img.shields.io/badge/platforms-Windows%20%7C%20Linux%20%7C%20macOS-blue)
[![WakaTime](https://wakatime.com/badge/user/28f6c354-43b3-4634-8ec1-631893fe27d0/project/2ebf4779-d642-42e8-b6ea-15c460d24085.svg)](https://wakatime.com/badge/user/28f6c354-43b3-4634-8ec1-631893fe27d0/project/2ebf4779-d642-42e8-b6ea-15c460d24085)
[![GitHub Commits](https://img.shields.io/github/commit-activity/t/BrenoFariasdaSilva/Authy-iOS-MiTM/main)](https://github.com/BrenoFariasdaSilva/Authy-iOS-MiTM/commits/main)
![GitHub Language Count](https://img.shields.io/github/languages/count/BrenoFariasdaSilva/Authy-iOS-MiTM)
[![GitHub Created At](https://img.shields.io/github/created-at/BrenoFariasdaSilva/Authy-iOS-MiTM)](https://github.com/BrenoFariasdaSilva/Authy-iOS-MiTM)
[![Closed Issues](https://img.shields.io/github/issues-closed/BrenoFariasdaSilva/Authy-iOS-MiTM)](https://github.com/BrenoFariasdaSilva/Authy-iOS-MiTM/issues?q=is%3Aissue+is%3Aclosed)
[![Closed Pull Requests](https://img.shields.io/github/issues-pr-closed/BrenoFariasdaSilva/Authy-iOS-MiTM)](https://github.com/BrenoFariasdaSilva/Authy-iOS-MiTM/pulls?q=is%3Apr+is%3Aclosed)
[![Monthly Commits](https://img.shields.io/github/commit-activity/m/BrenoFariasdaSilva/Authy-iOS-MiTM/main)](https://github.com/BrenoFariasdaSilva/Authy-iOS-MiTM/commits)
![mitmproxy](https://img.shields.io/badge/mitmproxy-mitmproxy-3b687a)
![TOTP](https://img.shields.io/badge/TOTP-TOTP-1b7c85)
![Proton Export](https://img.shields.io/badge/Proton%20Export-Proton%20Authenticator-6d4aff)
![Repobeats Statistics](https://repobeats.axiom.co/api/embed/acb10c4d8be1329bb6b375f5170d258cc275e940.svg)

</div>


## Table of Contents
- [Authy-iOS-MiTM. ](#authy-ios-mitm-)
  - [Table of Contents](#table-of-contents)
  - [Introduction](#introduction)
  - [Requirements](#requirements)
  - [Repository Setup](#repository-setup)
    - [1. Install Python](#1-install-python)
      - [Linux](#linux)
      - [macOS](#macos)
      - [Windows](#windows)
    - [2. Install `make` utility](#2-install-make-utility)
      - [Linux](#linux-1)
      - [macOS](#macos-1)
      - [Windows](#windows-1)
    - [3. Clone the repository](#3-clone-the-repository)
    - [4. Virtual environment (Strongly Recommended)](#4-virtual-environment-strongly-recommended)
    - [5. Install dependencies](#5-install-dependencies)
  - [Setting up and Using the Project](#setting-up-and-using-the-project)
    - [Step 1: Setting up mitmproxy](#step-1-setting-up-mitmproxy)
      - [Installing the mitmproxy root certificate on iOS](#installing-the-mitmproxy-root-certificate-on-ios)
    - [Troubleshooting / Alternative Method](#troubleshooting--alternative-method)
    - [Step 2: Dumping tokens](#step-2-dumping-tokens)
      - [How to find the correct packet in mitmweb](#how-to-find-the-correct-packet-in-mitmweb)
    - [Step 3: Setting Up Requirements](#step-3-setting-up-requirements)
    - [Step 4: Decrypting tokens](#step-4-decrypting-tokens)
    - [Proton Authenticator support](#proton-authenticator-support)
  - [Troubleshooting / Alternative Method](#troubleshooting--alternative-method-1)
    - [QR Generation Issues on Windows](#qr-generation-issues-on-windows)
    - [About `URIs.json`](#about-urisjson)
    - [Cleaning the Project](#cleaning-the-project)
  - [Compatibility note](#compatibility-note)
  - [Other info](#other-info)
  - [Contributing](#contributing)
  - [License](#license)
    - [Apache License 2.0](#apache-license-20)

## Introduction

This repository provides a guide and scripts to extract authenticator tokens from the [Authy iOS App](https://apps.apple.com/br/app/twilio-authy/id494168017) using [**MITMProxy** (Man-in-the-Middle proxy)](https://www.mitmproxy.org/). [Authy](https://apps.apple.com/br/app/twilio-authy/id494168017) is a popular two-factor authentication (2FA) app that provides an additional layer of security for your online accounts. However, it does not provide a built-in way to export or backup your tokens. Also, since the [Authy Desktop App was discontinued](https://help.twilio.com/articles/22771146070299-User-guide-End-of-Life-EOL-for-Twilio-Authy-Desktop-app), exporting tokens from the Authy Desktop App is no longer an option.  
So, by using MITMProxy, it enables you to capture HTTPS traffic, extract encrypted tokens, and decrypt them to obtain authenticator seeds.
In a short way, you install MITMProxy, set manually the proxy on your iOS device to be the MITMProxy installed on your computer, so, when you log-out and log back in, as your computer is the proxy for your iOS device, it will capture the HTTPS traffic from the Authy app, which contains your authenticator tokens file (`authenticator_tokens.json`) in encrypted form. After that, you can decrypt the tokens using a Python script and your backup password and export validated TOTP credentials. See the destination matrix below for the specific import method each app supports.

> [!NOTE]
> You can also store the TOTP URIs in a password manager that supports TOTP, such as [Bitwarden](https://bitwarden.com/help/integrated-authenticator/). BitWarden, inside each login, there is a field below the password field called "Authenticator Key (TOTP)", where you can paste the TOTP URI, and BitWarden will automatically generate the TOTP codes for you. Unfortunately, to actually view the 30-second codes, you need a BitWarden Premium subscription, but this is a good option to store your TOTP URIs securely for backup purposes, rather than storing them in a text file or a JSON file, which is not secure.
>
> Honestly, I would recommend you store the TOTP URIs in Bitwarden and then export the Bitwarden vault periodically as a backup and import it into the Apple's Passwords app, as it will detect the TOTP URIs and generate the TOTP codes for you, so you can use the Passwords app as your main authenticator app. This way, you can have a secure backup of your TOTP URIs and also use them in the Passwords app, which I'm pretty sure is built-in in iOS and MacOS for a few years now and is completely free to use.

---

## Requirements

- A computer (Windows/Mac/Linux)
- An iOS/iPadOS device (using a secondary device is recommended)
- A basic understanding of the command line and running Python scripts
- [mitmproxy](https://www.mitmproxy.org) installed on your computer
- [Python 3.13.1+](https://www.python.org) installed on your computer
- [Make](https://www.gnu.org/software/make/) installed on your computer (optional, but strongly recommended to simplify setup and usage)
- **Windows-specific:** Microsoft Visual C++ Build Tools (part of "Build Tools for Visual Studio") — required by some Python packages that need compilation.

---

## Repository Setup

Before running the project, ensure that both **Python** and the **make utility** are installed on your system. Follow the instructions below according to your operating system.

### 1. Install Python

The project requires **Python 3.9 or higher**.

#### Linux
On Debian/Ubuntu-based distributions:

```bash
sudo apt update
sudo apt install python3 python3-venv python3-pip -y
```

On Fedora/RHEL-based distributions:

```bash
sudo dnf install python3 python3-venv python3-pip -y
```

Verify installation:

```bash
python3 --version
```

#### macOS
1. Install via Homebrew (recommended):

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)" # if Homebrew not installed
brew install python
```

2. Verify installation:

```bash
python3 --version
```

#### Windows
1. Download Python from the official website: [https://www.python.org/downloads/windows/](https://www.python.org/downloads/windows/)
2. Run the installer and check **“Add Python to PATH”**.
3. Verify installation:

```powershell
python --version
```

---

### 2. Install `make` utility

The `make` utility is used to automate tasks such as setting up the virtual environment and installing dependencies.

#### Linux
`make` is usually pre-installed. If not:

```bash
sudo apt install build-essential -y  # Debian/Ubuntu
sudo dnf install make -y            # Fedora/RHEL
make --version
```

#### macOS
`make` comes pre-installed with Xcode Command Line Tools:

```bash
xcode-select --install
make --version
```

#### Windows
1. Install via [Chocolatey](https://chocolatey.org/):

```powershell
choco install make
```

Or, install [GnuWin32 Make](http://gnuwin32.sourceforge.net/packages/make.htm).

2. Verify installation:

```powershell
make --version
```

---

### 3. Clone the repository

1. Clone the repository with the following command:

   ```bash
   git clone https://github.com/BrenoFariasDaSilva/Authy-iOS-MiTM.git
   cd Authy-iOS-MiTM
   ```

### 4. Virtual environment (Strongly Recommended)

With `make`:

```bash
make venv
source venv/bin/activate # Linux/macOS
venv\Scripts\activate # Windows
```

Or manually:

```bash
python -m venv venv
source venv/bin/activate # Linux/macOS
venv\Scripts\activate # Windows
```

### 5. Install dependencies

1. Install Python packages:

With `make`:

```bash
make dependencies
```

Or manually:

```bash
pip install -r requirements.txt
```

---

## Setting up and Using the Project

### Step 1: Setting up mitmproxy

Extracting tokens works by capturing HTTPS traffic received by the Authy app after logging in. This traffic contains your tokens in encrypted form, which is then decrypted in a later step so that you can access your authenticator seeds. In order to receive this traffic, we use mitmproxy, which is an easy-to-use tool that allows you to intercept traffic from apps and websites on your device.

To begin, install [mitmproxy](https://www.mitmproxy.org) on your computer, then run:

```bash
mitmweb --allow-hosts "api.authy.com"
```

in your terminal to launch mitmweb (which is a user-friendly interface for mitmproxy) with HTTPS proxying on for `api.authy.com`. Once proxying has started, connect your iOS device to the proxy:

**On iOS:**  
Settings → Wi-Fi → (your network) → Configure Proxy → set to "Manual"  
Enter your computer's private IP for "Server" and 8080 for "Port".

> [!NOTE]
> Your computer's private IP can be found in its Wi-Fi/network settings, and is typically in the format 192.168.x.x or 10.x.x.x.

---

#### Installing the mitmproxy root certificate on iOS

Once your iOS device is connected to the proxy, you must install the mitmproxy root CA certificate. This is required for HTTPS proxying.  
The root CA keys mitmproxy uses are randomly generated for each installation and are not shared.

1. On your iOS device (with the proxy connected), open Safari and visit:  
  `mitm.it`
2. Under the **iOS** section, tap **"Get mitmproxy-ca-cert.pem"**.
3. Tap **Allow** on the iOS message asking to download a configuration profile.

At this point, the profile is downloaded but **not yet installed**.

4. Go to:  
  **Settings → General → VPN & Device Management**  
  Inside this menu, you will see the downloaded "mitmproxy" profile.  
  Tap it, then tap **Install** (top right corner), and confirm when prompted.

5. **Only after installing the profile**, go to:  
  **Settings → General → About → Certificate Trust Settings**  
  Find **mitmproxy** in the list and toggle **"Enable Full Trust for Root Certificates"** to ON.

---

**Important:** Failure to install the profile via **VPN & Device Management** and then enable full trust in **Certificate Trust Settings** will cause Authy to fail with an SSL validation error.

At this point, you have completed the process of setting up mitmproxy to capture HTTPS traffic from your iOS device. Keep the proxy connected for the next step, which is dumping tokens received from the Authy iOS app.

### Troubleshooting / Alternative Method

Some users reported issues where mitmproxy didn’t capture traffic correctly, or where Authy failed with integrity/SSL errors.  
If you face this, try the following sequence (thanks to **fpwex9** for sharing a working setup on macOS + iOS in [here]( https://gist.github.com/gboudreau/94bb0c11a6209c82418d01a59d958c93?permalink_comment_id=5761814#gistcomment-5761814)):

**1. File descriptor limit (macOS only)**  
If mitmproxy complains about “too many open files”, increase the limit before starting it:

```bash
sudo launchctl limit maxfiles 65536 200000
ulimit -n 65536
```

**2. Start mitmproxy with limited interception (Command 1):**

```bash
mitmweb --allow-hosts "api.authy.com"
```

At this stage, you should be able to open the Authy client, enter your phone number, and send the confirmation request to your second device. The Flow List may still be empty at this point.

**3. Switch to full interception (Command 2):**

```bash
mitmweb --listen-host 0.0.0.0 --listen-port 8080
```

Starting directly with this command may cause an “Integrity check” error in Authy.  
Instead, use this sequence:

- Start with **Command 1**.  
- Launch Authy, enter your phone number, and send the confirmation request.  
- **Before confirming on the second device**, stop mitmproxy and restart it with **Command 2**.  
- Confirm on the second device.  
- Authy should authorize successfully, and mitmproxy will capture the required data.

💡 Tip: You may need to retry 2–3 times with slightly different timing before it works. Be patient.

---

### Step 2: Dumping tokens

> [!NOTE]
> In order for this to work, you must have your Authy tokens synced to the cloud and you must have a backup password set. It is recommended to dump tokens with a secondary device in case something goes wrong.

> [!WARNING]
> If you're only using Authy on a single device, don't forget to [enable Authy multi-device](https://help.twilio.com/articles/19753646900379-Enable-or-Disable-Authy-Multi-Device) before logging out. If you don't, you won't be able to log back into your account and you will have to wait 24 hours for Twilio to recover it.

The first step in dumping tokens is to sign out of the Authy app on your device. Unfortunately, Twilio did not implement a "sign out" feature in the app, so you must delete and reinstall the Authy app from the App Store if you are already signed in. With the proxy connected, sign back in to the app normally (enter your phone number and then authenticate via SMS/phone call/existing device), and then stop once the app asks you for your backup password.

> [!NOTE]
> If you get an "attestation token" error, try opening the Authy app with the proxy disconnected, enter your phone number, and then connect to the proxy before you tap on SMS/phone call/existing device verification.

At this point, mitmproxy should have captured your authenticator tokens in encrypted form.

#### How to find the correct packet in mitmweb

In the mitmweb UI, it’s common to see **many** smaller packets — often POST requests — each containing only a single token.  
These are **not** the ones you want. The correct request contains **all tokens together** in a single response.

1. In the **Flow List** tab, use the search box to look for `"token"`.
2. Among the results, locate the first **GET** request (not POST).
3. Look at the **Size** column — the correct packet will be noticeably larger than the others (typically a few KB if you have many tokens).
4. Open this GET request and check its **Response**; it should look similar to:

  ```json
  {
    "authenticator_tokens": [
     {
      "account_type": "example",
      "digits": 6,
      "encrypted_seed": "something",
      "issuer": "Example.com",
      "key_derivation_iterations": 100000,
      "logo": "example",
      "name": "Example.com",
      "original_name": "Example.com",
      "password_timestamp": 12345678,
      "salt": "something",
      "unique_id": "123456",
      "unique_iv": null
     },
     ...
    ]
  }
  ```

💡 Tip: The right packet is usually one large GET request of 5–10 KB or more, depending on how many tokens you have.

Once found, switch to the Flow tab in mitmweb and click Download to save it as authenticator_tokens.  
We strongly recommend renaming this file to authenticator_tokens.json, but if you don’t, the script will automatically detect it and add the .json extension as needed, but this is not recommended as it may cause unknown issues.

After that, disconnect your device from the proxy (select "Off" in Settings → Wi-Fi → (your network) → Configure Proxy) before exiting mitmweb (Ctrl+C in the terminal) and continuing to the next step.

### Step 3: Setting Up Requirements

Before decrypting your tokens, you need install all of the other requirements. 
First, you must ensure you have [Python 3.13.1+](https://www.python.org) installed on your computer. After that, verify that you have `Make` installed on your computer (it comes pre-installed on Linux and Mac, but Windows users can install it via [Chocolatey](https://chocolatey.org/install) with `choco install make`), then run `make dependencies` to set up a Python virtual environment and install the required dependencies. If you don't have `Make` installed, you can manually set up a Python virtual environment and install the dependencies by following these steps:
1. Open your terminal and navigate to the repository folder.
2. Create a virtual environment by running `python -m venv venv` (or `python3 -m venv venv` depending on your system).
3. Activate the virtual environment:
  - On Windows, run `venv\Scripts\activate`
  - On Mac/Linux, run `source venv/bin/activate`
4. Install the required dependencies by running `pip install -r requirements.txt`

The backup password is requested through a masked terminal prompt by default. For controlled automation, set `BACKUP_PASSWORD` in the process environment; avoid shell history, checked-in files, and persistent `.env` files. This tool does not load `.env` automatically. Never paste a password into a command line argument.

### Step 4: Decrypting tokens

Save the downloaded encrypted capture in a private location. `make` runs the unified interactive CLI, asks for the capture path and target, and prompts for the backup password. It creates a random private directory under the OS temporary directory and prints its path. Decrypted credentials, URI files, optional Proton import and optional QR images go there. QR images are skipped unless you answer `y` to the warning. Each QR image contains a reusable secret; generation is entirely local.

For a chosen directory, create a private directory outside the repository and set `AUTHY_OUTPUT_DIR` before running `make`. On macOS/Linux, use `mkdir -m 700 /path/to/private-export`; existing directories must have no group or other permissions. Run steps individually with `python decrypt.py --input /path/to/capture.json --output-dir /path/to/private-export`, followed by the URI step with the same output directory. The URI and QR steps read the previous export in that directory. QR generation requires `python generate_qr_codes.py --generate --output-dir /path/to/private-export`.

#### Unified command line

Run `python main.py --help` (or `python3 main.py --help` on macOS/Linux) to see the modes. `python main.py` and `make run` retain the guided flow. For repeatable runs, supply all paths and the target explicitly:

```sh
python3 main.py check --input /path/to/capture.json
python3 main.py decrypt --input /path/to/capture.json --output-dir /path/to/private-export
python3 main.py export --input /path/to/private-export/decrypted_tokens.json --output-dir /path/to/private-export --target Aegis
python3 main.py verify --input /path/to/private-export/decrypted_tokens.json
```

On Windows PowerShell, use the same options with `python` and Windows paths:

```powershell
python main.py check --input C:\private\capture.json
python main.py decrypt --input C:\private\capture.json --output-dir C:\private\export
python main.py export --input C:\private\export\decrypted_tokens.json --output-dir C:\private\export --target Aegis
python main.py verify --input C:\private\export\decrypted_tokens.json
```

`check` tests installed dependencies and required capture fields without decrypting or printing secrets. `verify` compares decrypted entries with Authy offline through masked prompts and writes no files; `export --verify` performs that comparison before export. Valid targets are `2FA` (2FAS Auth), `Aegis`, `Google Authenticator`, `Microsoft Authenticator`, and `Proton Authenticator`. Quote names containing spaces. Add `--qr` to `export` only when local QR images are needed. QR generation is off by default.

| Target | Direct bulk file from this tool | Other path | Evidence and validation |
| --- | --- | --- | --- |
| Aegis | `aegis_uris.txt`: plaintext `otpauth://` URI per line, **not** a native vault backup | Individual QR images | [Aegis import text](https://github.com/beemdevelopment/Aegis/blob/d5b5246efee1fa2c0cf2466e3df87a4f8b33a2f8/app/src/main/res/values/strings.xml) and [URI importer](https://github.com/beemdevelopment/Aegis/blob/d5b5246efee1fa2c0cf2466e3df87a4f8b33a2f8/app/src/main/java/com/beemdevelopment/aegis/importers/GoogleAuthUriImporter.java); synthetic URI parsing only, no Aegis app import run |
| 2FAS Auth | `twofas_backup.2fas`: unencrypted Android schema 4 backup | Individual QR images | [2FAS import help](https://2fas.com/support/2fas-auth-mobile-app/which-imports-are-supported-in-the-2fas-app/), [schema](https://github.com/twofas/2fas-android/blob/4ad83b2b94967993db55dd36dcb2e258646eb7b6/data/services/src/main/java/com/twofasapp/data/services/domain/BackupContent.kt), [service fields](https://github.com/twofas/2fas-android/blob/4ad83b2b94967993db55dd36dcb2e258646eb7b6/data/services/src/main/java/com/twofasapp/data/services/domain/BackupService.kt); synthetic schema and URI checks only, no Android or iOS app import run |
| Proton Authenticator | `proton_authenticator.json`: plaintext version 1 export | Individual QR images | [Proton exporter and importer](https://github.com/protonpass/proton-pass-common/blob/c566d8e0efb9b7ba29f715280d1e42c22560ebcc/proton-authenticator/src/entry/exporter.rs); synthetic shape and URI checks only, no Proton app import run |
| Google Authenticator | None | Individual QR images | No bulk file verified; no app version tested |
| Microsoft Authenticator | None | Individual QR images; confirm each account in app | No bulk file verified; no app version tested |

All runs also produce `URIs.json` and `URIs.txt` for local interchange. `URIs.json` is this project's `{ "URIs": [{ "name": ..., "uri": ... }] }` format, **not** a direct import file for every authenticator. `URIs.txt` is a URI list; only the Aegis import path above is confirmed as bulk. Neither file is interchangeable with a `.2fas` backup or Proton export. These checks used source commits shown in the table, not installed target app versions. The direct file paths are source-supported and synthetic-validated, but target-app acceptance remains untested.

The exporter accepts only validated TOTP entries. Issuer and account label are encoded separately in URIs; digits (6–8), SHA1/SHA256/SHA512 and period (1–3600 seconds) are retained. The 2FAS backup also stores these fields explicitly. Duplicate labels remain separate entries. For 2FAS, duplicate secrets in the export batch cause a whole-batch failure because its importer filters existing secrets; an already present secret on the destination can still be skipped. Unsupported types, malformed secrets and incomplete batches fail before any export file is written. After success, the command prints `successful`, `unsupported` and `skipped` counts for the selected target without credentials; unsupported or skipped entries are never silently omitted.

The backup password is read from a masked prompt in an interactive terminal or from `BACKUP_PASSWORD` already present in the process environment. Set it through a secret manager or inherited environment for automation; do not put the password in a command argument or shell assignment that could enter history. A missing password in a noninteractive process fails. Use a new private output directory for each export because existing files are never overwritten. The separate `decrypt.py`, `generate_uris.py`, and `generate_qr_codes.py` commands remain available for compatibility; the latter two retain their interactive or explicit opt-in behavior.

These command forms were exercised on macOS. Windows and Linux syntax is documented but has not been run on those systems.

#### Synthetic regression tests

From the repository root, use Python 3.12 or 3.13 and run the same checks as CI:

```sh
python3 -m venv /tmp/authy-synthetic-tests
/tmp/authy-synthetic-tests/bin/python -m pip install -r requirements.txt
/tmp/authy-synthetic-tests/bin/python -m pip check
/tmp/authy-synthetic-tests/bin/python -m compileall -q decrypt.py generate_uris.py generate_qr_codes.py offline_totp.py secret_files.py main.py tests
/tmp/authy-synthetic-tests/bin/python tests/run_suite.py
git diff --check
```

On Windows, replace the virtual environment path with a private temporary path and use its `Scripts\python.exe`. The runner prints the number of collected tests and exits unsuccessfully for empty collection, errors, or failed assertions. GitHub Actions runs this suite on Python 3.12 and 3.13 on Ubuntu, macOS, and Windows; the tests do not contact Authy or destination apps. Platform results should be read from the workflow for the exact commit being evaluated. Target app import behavior is not validated by this suite.

To add a case, build an encrypted token with `tests/test_credentials.py`'s `token()` helper and an obviously dummy password or seed. Write capture and export files only under `tempfile.TemporaryDirectory()`, then assert on decoded output or a specific rejection and the absence of partial files. `tests/test_pipeline_regressions.py` shows full stage examples; `tests/test_offline_totp.py` checks the public RFC 6238 vectors. Never add captured account data, real seeds, passwords, or generated exports to the repository or CI artifacts.

New files are created with private permissions where the OS supports them. Existing files are never overwritten; choose a fresh directory for another run. A failed batch removes files created in that batch, but does not remove existing exports. On Windows, filesystem ACLs and hard-link support vary; review your directory's ACLs before using it. OS temporary folders, SSDs and cloud-synced folders may retain copies or backups; deletion is not guaranteed secure erasure.

After import, move the exports into the selected authenticator and protect or deliberately remove the local files and encrypted capture. Do not leave reusable seeds or QR images in a shared or synced folder.

**Safe exit checklist:** On the iOS device, set Settings → Wi-Fi → your network → Configure Proxy to Off. Remove the user-installed mitmproxy profile in Settings → General → VPN & Device Management, and disable/remove its trust under Settings → General → About → Certificate Trust Settings. Confirm normal network access. These are manual device steps; the scripts do not change iOS settings or Authy account state.

### Optional offline comparison before migration

With the virtual environment active and `decrypted_tokens.json` ready, run the URI step directly before importing anything. Use a fresh private output directory or move the earlier URI exports before rerunning; existing files are not overwritten. The default `make` flow skips comparison and labels each entry **not checked, unverified**.

```sh
python generate_uris.py --verify --output-dir /path/to/private-export
```

1. Select the target app. Check automatic clock synchronization on the device running Authy and the computer running the tool. Use a private terminal. Entries appear in decrypted file order, before sorting for export.
2. For each account, wait for Authy to show a newly refreshed code. You can switch between Authy and the terminal on one device. Type `y`, press Enter, then type the code including any leading zeros and press Enter. Both prompts hide input. Press Enter at the first prompt to skip the entry.
3. **Manually matched** means the entered code matched the locally generated TOTP for that entry and time step only. **Mismatched** means the two codes differed. Check the account, clock and parameters, then retry with a fresh code. **Inconclusive** means the input was invalid, hidden input was unavailable, the clock moved backwards, or timing was unsafe. Rerun the command and skip other entries to retry.

The comparison uses the exported SHA1, SHA256 or SHA512 algorithm, 6–8 digits and period in seconds. It rejects comparisons that cross a time step during code entry or finish within two seconds of a boundary. Periods of four seconds or less leave too little time for manual checks. Unsupported token types fail validation before any comparison.

**Export still includes unverified entries**, including mismatches. Keep Authy available and resolve them before migrating. The tool contacts no provider or Authy API and saves no comparison codes or results. The decrypted file and URI, Proton and QR exports still contain secrets. Keep them private.

### Proton Authenticator support

**Proton Authenticator** requires a specific JSON format for bulk import, which is different from the standard `URIs.json` file. When you select Proton Authenticator in the script, it will generate a file named `proton_authenticator.json` with the required format:

```json
{
  "version": 1,
  "entries": [
    {
      "id": "...",
      "content": {
        "uri": "otpauth://totp/Adobe?secret=...&digits=6&algorithm=SHA1&period=30&issuer=",
        "entry_type": "Totp",
        "name": "Adobe"
      },
      "note": null
    },
    ...
  ]
}
```

This matches Proton's documented open-source version 1 export shape. The script creates it when Proton Authenticator is selected. Actual target-app import has not been run here.

> [!NOTE]
Credential export now rejects the whole batch if any entry fails validation. It reports only the count, entry number, and a safe reason, exits with a nonzero status, and does not create a new decrypted file or downstream URI exports. Existing exports remain untouched. A padding failure may indicate a wrong backup password or damaged ciphertext.

The captured `authenticator_tokens` schema supplies `digits`, but does not supply algorithm or period. For its 6-digit authenticator entries, this tool assumes SHA1 and 30 seconds, consistent with the existing export behavior and the usual Authy authenticator account flow. This is an interoperability assumption, not a value proven by the captured metadata or required by RFC 6238. Entries with other digit lengths require explicit `algorithm` and `period` metadata; unknown token types fail. A null `unique_iv` represents Authy's legacy zero IV, as documented by the repository's earlier compatibility change. Decrypted seeds are expected to be Base32 text; only an explicitly marked `seed_encoding: "raw"` entry is interpreted as key bytes and encoded into Base32. Compare each entry with Authy before relying on a migration.

RFC 6238 defines TOTP and recommends a 30-second time step, while allowing SHA256 and SHA512; it does not prove a captured account's parameters. Google's [Key URI Format](https://github.com/google/google-authenticator/wiki/Key-Uri-Format) specifies the Base32 `secret`, label, issuer and optional algorithm, digits and period URI parameters. [RFC 6238](https://datatracker.ietf.org/doc/html/rfc6238) is the primary TOTP specification.

---

## Troubleshooting / Alternative Method

### QR Generation Issues on Windows

Some users have reported that generated QR files may:
- Use incorrect extensions (e.g., `.wav` instead of `.png`);
- Contain invalid filenames or fail to save properly.

To resolve or prevent these issues:

1. Ensure `Pillow` and `qrcode` were installed successfully inside the virtual environment.
2. Avoid special or reserved Windows filenames (e.g., `CON`, `PRN`, `AUX`, etc.).
3. If encoding issues persist, try running the QR generation script from a **POSIX-like environment** such as:
  - **WSL (Windows Subsystem for Linux)**
  - **Git Bash**
  - **macOS/Linux**
4. As a fallback, use individual local QR images if your app supports scanning them. For Aegis bulk import, use `aegis_uris.txt`.

---

### About `URIs.json`

`URIs.json` is a project-specific list of TOTP URIs for local tools and QR generation. It is not a native authenticator backup. `URIs.txt` contains one URI per line. Never submit **otpauth://** URIs to an online QR service.

---

### Cleaning the Project

If you encounter environment or dependency issues, you can safely clean and rebuild everything:

```bash
# Remove the virtual environment and temporary files (PowerShell)
Remove-Item -Recurse -Force .\venv
Get-ChildItem -Recurse -Filter *.pyc | Remove-Item -Force
Get-ChildItem -Recurse -Directory -Filter __pycache__ | Remove-Item -Recurse -Force

# Recreate the environment
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

This ensures a clean setup equivalent to running `make clean && make`.

## Compatibility note

This method will never work on unrooted Android devices due to the fact that the Authy app only trusts root certificates from the system store and rooting being needed to add certificates to the system store. If you have a rooted Android device and would like to use this guide, add the mitmproxy certificate to the system store instead, and you should be able to follow this guide normally. The reason this works on iOS is that iOS treats system root CAs and user-installed root CAs the same by default, and unless an app uses SSL pinning or some other method to deny user-installed root CAs, it can be HTTPS intercepted via a MiTM attack without a jailbreak needed. If Twilio wants to patch this by implementing SSL pinning, they absolutely can.

## Other info

You can find some more information on the comments of this GitHub Gist: [https://gist.github.com/gboudreau/94bb0c11a6209c82418d01a59d958c93](https://gist.github.com/gboudreau/94bb0c11a6209c82418d01a59d958c93).

If something goes wrong while following this guide, please file a GitHub issue and I will look into it.

---

## Contributing

The guide for contributing is in the [CONTRIBUTING.md](CONTRIBUTING.md) file. If you have any suggestions or improvements, feel free to open an issue or a pull request.

---

## License

### Apache License 2.0

This project is licensed under the [Apache License 2.0](LICENSE). This license permits use, modification, distribution, and sublicense of the code for both private and commercial purposes, provided that the original copyright notice and a disclaimer of warranty are included in all copies or substantial portions of the software. It also requires a clear attribution back to the original author(s) of the repository. For more details, see the [LICENSE](LICENSE) file in this repository.
