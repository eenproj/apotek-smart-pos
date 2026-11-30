#!/usr/bin/env python3
"""Apply the M7.4 authorization overlay locally. No deployment or remote calls."""
from pathlib import Path
import py_compile
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"

def fail(message):
    raise RuntimeError(message)

def replace_exact_or_variant(text, variants, replacement, label):
    found = False
    for old in variants:
        if old in text:
            text = text.replace(old, replacement)
            found = True
    return text, found

def main():
    release = TOOLS / "m7-release.py"
    legacy_auth = TOOLS / "m7-authorization.py"
    new_auth = TOOLS / "m7-authorization-m7.4.py"
    backup = TOOLS / "m7-release.py.pre-m7.4"

    for path in (release, legacy_auth):
        if not path.is_file():
            fail(f"Required source script missing: {path}")

    # Preserve the original release script before changing its encoding literals.
    if not backup.exists():
        backup.write_bytes(release.read_bytes())

    release_text = release.read_text(encoding="utf-8")
    fixed_release = release_text
    # Normalize common mojibake forms of an em dash to a real Unicode em dash.
    for bad in ("ΓÇö", "╬ô├ç├╢", "â€”", "Ã¢â‚¬â€"):
        fixed_release = fixed_release.replace(bad, "—")
    if fixed_release != release_text:
        release.write_text(fixed_release, encoding="utf-8", newline="\n")

    # Create a distinct M7.4 gate from the known M7.3 gate.
    auth_text = legacy_auth.read_text(encoding="utf-8")
    auth_text = auth_text.replace(
        '"""M7.3 final production release authorization gate.',
        '"""M7.4 production release authorization gate.'
    )
    auth_text = auth_text.replace("M7.3", "M7.4")
    auth_text = auth_text.replace(
        "ΓÇö", "—"
    ).replace("╬ô├ç├╢", "—").replace("â€”", "—")
    auth_text = auth_text.replace(
        "M7.3-PRODUCTION-RELEASE-AUTHORIZATION.json",
        "M7.4-PRODUCTION-RELEASE-AUTHORIZATION.json"
    )

    # Ensure the generated gate writes only to the M7.4 authorization filename.
    if "M7.4-PRODUCTION-RELEASE-AUTHORIZATION.json" not in auth_text:
        fail("Could not confirm the M7.4 authorization output filename.")
    if "M7.3-PRODUCTION-RELEASE-AUTHORIZATION.json" in auth_text:
        fail("Legacy M7.3 output filename remains in generated authorization script.")

    new_auth.write_text(auth_text, encoding="utf-8", newline="\n")

    # Syntax-check all scripts before reporting success.
    py_compile.compile(str(release), doraise=True)
    py_compile.compile(str(new_auth), doraise=True)

    print("[PASS] Original m7-release.py backed up at tools\\m7-release.py.pre-m7.4")
    print("[PASS] m7-release.py encoding literals normalized where needed")
    print("[PASS] Created tools\\m7-authorization-m7.4.py")
    print("[PASS] Python syntax checks passed")
    print("[INFO] No deployment, remote request, or spreadsheet write was performed.")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        raise SystemExit(1)
