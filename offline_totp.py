"""Local comparison for entries already validated by the URI exporter."""
import base64
import getpass
import hmac
import sys
import time
import warnings


def _totp(token, timestamp):
    """RFC 6238 with Unix epoch T0 and the exported TOTP parameters."""
    seed = token["decrypted_seed"]
    key = base64.b32decode(seed + "=" * (-len(seed) % 8))
    counter = int(timestamp // token["period"])
    digest = hmac.digest(key, counter.to_bytes(8, "big"), token["algorithm"].lower())
    offset = digest[-1] & 15
    value = int.from_bytes(digest[offset:offset + 4], "big") & 0x7fffffff
    digits = token["digits"]
    return str(value % (10 ** digits)).zfill(digits)


def _hidden(prompt):
    # Never allow getpass to fall back to echoing a code.
    if not sys.stdin.isatty():
        raise getpass.GetPassWarning("hidden input unavailable")
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        return getpass.getpass(prompt)


def compare_entry(token):
    """Return only a display status. Never accept adjacent time steps."""
    period = token["period"]
    digits = token["digits"]
    if period <= 4:
        return "inconclusive (period too short for manual entry), unverified"
    print(f"{token['algorithm']}, {digits} digits, {period}s period. "
          "Wait for a fresh Authy code, then switch back here.")
    try:
        if _hidden("Type y to compare now or press Enter to skip (hidden): ").lower() != "y":
            return "not checked, unverified"
        start = time.time()
        supplied = _hidden("Enter the fresh Authy code (hidden): ")
        end = time.time()
    except UnicodeError:
        return "inconclusive (invalid input), unverified"
    except (getpass.GetPassWarning, EOFError, OSError):
        return "inconclusive (hidden input unavailable), unverified"
    if len(supplied) != digits or not supplied.isascii() or not supplied.isdigit():
        return "inconclusive (invalid input), unverified"
    if (start < 0 or end < start or start // period != end // period
            or min(end % period, period - end % period) < 2):
        return "inconclusive (clock or window boundary), unverified"
    if hmac.compare_digest(_totp(token, end), supplied):
        return "locally generated, manually matched"
    return "locally generated, mismatched, unverified"
