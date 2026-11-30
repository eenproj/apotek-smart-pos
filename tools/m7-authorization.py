#!/usr/bin/env python3
"""M7.3 final production release authorization gate.

This utility validates the M7.2.2 release evidence and, only when explicitly
invoked with the required approval phrase, writes a local authorization record.
It NEVER deploys, calls remote services, changes GAS, changes GitHub Pages,
or writes to the production spreadsheet.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APPROVAL_PHRASE = "AUTHORIZE APOTEK M7 PRODUCTION RELEASE"
HEX64 = re.compile(r"^[0-9a-f]{64}$")
HEX40 = re.compile(r"^[0-9a-f]{40}$")
POSITIVE_INT = re.compile(r"^[1-9][0-9]*$")


def fail(message):
    raise ValueError(message)


def read_json(path):
    p = Path(path)
    if not p.is_file():
        fail(f"Required file not found: {p}")
    try:
        return json.loads(p.read_text(encoding="utf-8-sig"))
    except Exception as exc:
        fail(f"Invalid JSON in {p}: {exc}")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def resolve_repo_path(value):
    p = Path(value)
    return p if p.is_absolute() else ROOT / p


def check_file(path_value, expected_hash, expected_bytes, label):
    path = resolve_repo_path(path_value)
    if not path.is_file():
        fail(f"{label} missing: {path}")
    actual_hash = sha256(path)
    actual_bytes = path.stat().st_size
    if actual_hash.lower() != str(expected_hash).lower():
        fail(f"{label} SHA-256 mismatch: expected {expected_hash}, got {actual_hash}")
    if int(expected_bytes) != actual_bytes:
        fail(f"{label} byte-size mismatch: expected {expected_bytes}, got {actual_bytes}")
    return path, actual_hash, actual_bytes


def validate(args):
    manifest_path = resolve_repo_path(args.manifest)
    evidence_path = resolve_repo_path(args.backup_evidence)
    manifest = read_json(manifest_path)
    evidence = read_json(evidence_path)

    if manifest.get("deployment_performed") is not False:
        fail("Manifest must state deployment_performed=false before authorization.")
    approval = manifest.get("production_approval") or {}
    if approval.get("status") not in ("PENDING_OPERATOR_CONFIRMATION", "AUTHORIZED_BY_OPERATOR"):
        fail("Unexpected production_approval.status.")
    if approval.get("status") == "AUTHORIZED_BY_OPERATOR":
        fail("Manifest already records authorization; create a new prepared manifest before re-authorizing.")

    m6 = manifest.get("m6", {}).get("summary", {})
    for flag in ("static_predeploy_ready", "staging_verified", "production_release_ready"):
        if m6.get(flag) is not True:
            fail(f"M6 gate not satisfied: {flag} must be true.")
    if any(int(m6.get(k, 0)) != 0 for k in ("failed", "blocked", "skipped")):
        fail("M6 summary contains failed, blocked, or skipped checks.")
    if int(m6.get("passed", 0)) < 1:
        fail("M6 summary has no passed checks.")

    identity = manifest.get("production_identity") or {}
    if identity.get("verified") is not True or not identity.get("verified_by"):
        fail("Production identity is not explicitly verified in manifest.")
    if not str(identity.get("gas_production_deployment_id", "")).endswith("/exec"):
        fail("Production GAS deployment URL is missing or malformed.")
    if not POSITIVE_INT.fullmatch(str(identity.get("gas_previous_version", ""))):
        fail("Previous GAS version must be a positive numeric version.")
    if not HEX40.fullmatch(str(identity.get("pwa_previous_commit_sha", "")).lower()):
        fail("Previous PWA commit must be a 40-character Git SHA.")

    backup = manifest.get("backup") or {}
    if evidence.get("environment") != backup.get("environment"):
        fail("Backup evidence file environment differs from the manifest.")
    if evidence.get("backup_ref") != backup.get("backup_ref"):
        fail("backup_ref differs between the supplied evidence file and release manifest.")
    if evidence.get("json_restore_evidence") != backup.get("json_restore_evidence"):
        fail("json_restore_evidence differs between the supplied evidence file and release manifest.")
    if evidence.get("restore_test_method") != backup.get("restore_test_method"):
        fail("restore_test_method differs between the supplied evidence file and release manifest.")
    if evidence.get("production_identity_verified") is not True:
        fail("Supplied backup evidence must confirm production identity.")
    if backup.get("environment") != "production" or backup.get("restore_result") != "PASS":
        fail("Production backup evidence is incomplete or not PASS.")
    if backup.get("restore_tested") is not True:
        fail("Backup evidence must record restore_tested=true.")
    if backup.get("restore_test_method") != "json-validation-dry-run":
        fail("Expected M7.2.2 JSON validation dry-run evidence.")
    if backup.get("restore_test_environment") != "json-isolated-dry-run":
        fail("Unexpected JSON dry-run environment.")
    if backup.get("production_identity_verified") is not True:
        fail("Backup evidence does not confirm production identity.")

    j = backup.get("json_restore_evidence") or {}
    v = manifest.get("json_backup_validation") or {}
    if j.get("restore_mode") != "json-validation-dry-run" or j.get("write_to_production") is not False:
        fail("JSON restore evidence must explicitly be no-write.")
    if v.get("mode") != "json-validation-dry-run" or v.get("remote_restore_performed") is not False:
        fail("Manifest JSON validation section must explicitly state no remote restore.")
    if v.get("checks_are_operator_reported") is not True:
        fail("Operator-reported validation checks must be identified as such.")
    if j.get("backup_file") != Path(str(v.get("backup_file", ""))).name:
        fail("Backup JSON filename differs between backup evidence and manifest validation.")
    if j.get("backup_sha256") != v.get("backup_sha256") or j.get("backup_bytes") != v.get("backup_bytes"):
        fail("Backup JSON hash/size differs between evidence and manifest.")
    if j.get("validation_report_file") != Path(str(v.get("validation_report_file", ""))).name:
        fail("Dry-run report filename differs between backup evidence and manifest.")
    if j.get("validation_report_sha256") != v.get("validation_report_sha256") or j.get("validation_report_bytes") != v.get("validation_report_bytes"):
        fail("Dry-run report hash/size differs between evidence and manifest.")

    backup_file = v.get("backup_file")
    report_file = v.get("validation_report_file")
    if not backup_file or not report_file:
        fail("Manifest does not identify the JSON backup and dry-run report.")
    backup_path, backup_hash, backup_bytes = check_file(
        backup_file, v.get("backup_sha256"), v.get("backup_bytes"), "Backup JSON"
    )
    report_path, report_hash, report_bytes = check_file(
        report_file, v.get("validation_report_sha256"), v.get("validation_report_bytes"), "Dry-run report"
    )
    report = read_json(report_path)
    if report.get("write_to_production") is not False:
        fail("Dry-run report must set write_to_production=false.")
    if report.get("operational_data_modified") is not False:
        fail("Dry-run report must set operational_data_modified=false.")
    if report.get("source_backup_sha256") != backup_hash:
        fail("Dry-run report source backup hash does not match the actual backup file.")
    if report.get("source_backup_bytes") != backup_bytes:
        fail("Dry-run report source backup size does not match the actual backup file.")

    artifacts = manifest.get("artifacts") or {}
    verified_artifacts = {}
    for kind in ("gas", "pwa"):
        item = artifacts.get(kind) or {}
        path_value = item.get("path")
        if not path_value:
            fail(f"Manifest missing {kind} deployment archive reference.")
        path = resolve_repo_path(path_value)
        if not path.is_file():
            fail(f"{kind.upper()} archive missing: {path}")
        digest = sha256(path)
        if digest != item.get("sha256"):
            fail(f"{kind.upper()} archive SHA-256 mismatch.")
        if path.stat().st_size != int(item.get("bytes", -1)):
            fail(f"{kind.upper()} archive byte-size mismatch.")
        with zipfile.ZipFile(path) as archive:
            bad = archive.testzip()
            if bad:
                fail(f"{kind.upper()} archive CRC error in member: {bad}")
        verified_artifacts[kind] = {"path": str(path.relative_to(ROOT)), "sha256": digest, "bytes": path.stat().st_size}

    result = {
        "manifest_path": str(manifest_path.relative_to(ROOT)),
        "manifest_sha256": sha256(manifest_path),
        "backup_evidence_path": str(evidence_path.relative_to(ROOT)),
        "backup_file": str(backup_path.relative_to(ROOT)),
        "backup_sha256": backup_hash,
        "backup_bytes": backup_bytes,
        "dry_run_report": str(report_path.relative_to(ROOT)),
        "dry_run_report_sha256": report_hash,
        "dry_run_report_bytes": report_bytes,
        "artifacts": verified_artifacts,
        "release_id": manifest.get("release_id"),
        "production_identity": identity,
        "m6_summary": m6,
        "warning": "JSON dry-run checks are operator-reported; this validation does not prove a successful restore.",
    }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("check", "authorize"):
        p = sub.add_parser(name)
        p.add_argument("--manifest", default="dist/m7/M7-RELEASE-MANIFEST.json")
        p.add_argument("--backup-evidence", default="dist/m7/backup/PRODUCTION-BACKUP-EVIDENCE.v3.M7.2.2.json")
        if name == "authorize":
            p.add_argument("--approved-by", required=True)
            p.add_argument("--confirm-phrase", required=True)
    args = parser.parse_args()
    try:
        result = validate(args)
        print("[PASS] M6 readiness and production identity validated.")
        print("[PASS] Backup JSON and dry-run report filename/hash/size verified against actual files.")
        print("[PASS] GAS/PWA release archives SHA-256, size and ZIP CRC validated.")
        print("[PASS] Manifest confirms no deployment has occurred.")
        print("[WARNING] JSON dry-run checks remain operator-reported; no actual restore is certified.")
        if args.command == "check":
            print("[READY] M7.3 authorization pre-check passed. No approval recorded; no deployment performed.")
            return 0
        if args.confirm_phrase != APPROVAL_PHRASE:
            fail(f"Confirmation phrase must be exactly: {APPROVAL_PHRASE}")
        if not args.approved_by.strip():
            fail("--approved-by cannot be blank.")
        authorization = {
            "stage": "M7.3 — Final Production Release Authorization",
            "authorized_at": time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime()),
            "approved_by": args.approved_by.strip(),
            "approval_phrase_confirmed": True,
            "authorization_scope": "Permission for the operator to perform the documented production deployment manually.",
            "deployment_performed": False,
            "deployment_performed_by_tool": False,
            "release_validation": result,
        }
        out = ROOT / "dist/m7/M7.3-PRODUCTION-RELEASE-AUTHORIZATION.json"
        if out.exists():
            fail(f"Authorization file already exists; preserve it and review before overwrite: {out}")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(authorization, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"[AUTHORIZED] Operator approval record written: {out.relative_to(ROOT)}")
        print("[NOTICE] This records authorization only. It does NOT deploy GAS or PWA.")
        return 0
    except Exception as exc:
        print(f"[BLOCKED] {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
