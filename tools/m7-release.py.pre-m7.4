#!/usr/bin/env python3
"""M7 controlled production release gate. This tool NEVER deploys or mutates remote systems."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import sys
import time
import zipfile
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
HEX40 = re.compile(r"^[0-9a-fA-F]{40}$")
POSITIVE_INT = re.compile(r"^[1-9][0-9]*$")


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, obj):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def fail(msg):
    raise ValueError(msg)


def check_m6(report):
    summary = report.get("summary", {})
    required_flags = ("static_predeploy_ready", "staging_verified", "production_release_ready")
    if not all(summary.get(k) is True for k in required_flags):
        fail("M6 report is not fully authorized: all three readiness flags must be true")
    checks = report.get("checks", [])
    if any(c.get("status") != "PASS" for c in checks if c.get("critical", True)):
        fail("M6 report contains a non-PASS critical check")


def check_gas_deployment_url(value, label):
    parsed = urlparse(value or "")
    if parsed.scheme != "https" or parsed.netloc != "script.google.com" or not re.match(r"^/macros/s/[^/]+/exec/?$", parsed.path):
        fail(f"{label} must be a complete Google Apps Script /exec deployment URL")


def safe_root_file(relative_path, label, base_dir=None):
    """Resolve an evidence path beneath the project root; reject traversal/absolute paths."""
    raw = Path(str(relative_path or ""))
    if not str(relative_path or "").strip() or raw.is_absolute():
        fail(f"{label} must be a non-empty relative path under the project root")
    base = Path(base_dir).resolve() if base_dir else ROOT.resolve()
    candidate = (base / raw).resolve()
    try:
        candidate.relative_to(ROOT.resolve())
    except ValueError:
        fail(f"{label} escapes the project root")
    if not candidate.is_file():
        fail(f"{label} file not found: {relative_path}")
    return candidate


def check_json_backup_evidence(backup, evidence_path):
    """Validate a JSON-export + JSON-only dry-run; this does not perform a restore."""
    if backup.get("backup_type") != "pre-deployment-full-json-backup":
        fail("JSON backup evidence backup_type must be pre-deployment-full-json-backup")
    if backup.get("restore_test_environment") != "json-isolated-dry-run":
        fail("JSON dry-run environment must be json-isolated-dry-run")
    if backup.get("restore_test_method") != "json-validation-dry-run":
        fail("restore_test_method must be json-validation-dry-run")
    if backup.get("restore_tested") is not True or backup.get("restore_result") != "PASS":
        fail("JSON dry-run evidence must explicitly report restore_tested=true and restore_result=PASS")
    if not backup.get("restore_verified_by") or not backup.get("restore_tested_at"):
        fail("JSON dry-run evidence requires restore_verified_by and restore_tested_at")

    components = backup.get("components")
    required_components = {"json_backup", "gas_previous_version", "pwa_previous_commit"}
    if not isinstance(components, list) or not required_components.issubset(set(components)):
        fail("JSON backup components must include json_backup, gas_previous_version, pwa_previous_commit")

    refs = backup.get("backup_ref")
    if not isinstance(refs, dict):
        fail("backup_ref must be an object")
    for key in ("gas_production_deployment_id", "gas_previous_version", "pwa_previous_commit_sha"):
        if not refs.get(key):
            fail(f"backup_ref.{key} is required")

    json_ev = backup.get("json_restore_evidence")
    if not isinstance(json_ev, dict):
        fail("json_restore_evidence object is required for JSON-based dry-run")
    evidence_dir = Path(evidence_path).resolve().parent
    backup_file = safe_root_file(json_ev.get("backup_file"), "json_restore_evidence.backup_file", evidence_dir)
    backup_digest = sha(backup_file)
    backup_bytes = backup_file.stat().st_size
    if backup_digest != str(json_ev.get("backup_sha256", "")).lower():
        fail("Backup JSON SHA-256 does not match json_restore_evidence.backup_sha256")
    if backup_bytes != json_ev.get("backup_bytes"):
        fail("Backup JSON byte size does not match json_restore_evidence.backup_bytes")

    try:
        payload = read_json(backup_file)
    except Exception as exc:
        fail(f"Backup JSON cannot be parsed: {exc}")
    if not isinstance(payload, dict):
        fail("Backup JSON root must be an object")
    if payload.get("format") != "apotek-full-backup":
        fail("Backup JSON format must be apotek-full-backup")
    if str(payload.get("versiFormat")) != str(json_ev.get("backup_format_version", "")):
        fail("Backup JSON format version does not match evidence")
    if not isinstance(payload.get("data"), dict):
        fail("Backup JSON must contain a data object")
    for key in ("aplikasi", "dibuatPada", "dibuatOleh", "spreadsheetId"):
        if not payload.get(key):
            fail(f"Backup JSON metadata field {key} is missing")
    if json_ev.get("backup_format") != payload.get("format"):
        fail("Backup JSON format metadata does not match evidence")

    report_file = safe_root_file(json_ev.get("validation_report_file"), "json_restore_evidence.validation_report_file", evidence_dir)
    report_digest = sha(report_file)
    report_bytes = report_file.stat().st_size
    if report_digest != str(json_ev.get("validation_report_sha256", "")).lower():
        fail("Dry-run report SHA-256 does not match evidence")
    if report_bytes != json_ev.get("validation_report_bytes"):
        fail("Dry-run report byte size does not match evidence")
    try:
        report = read_json(report_file)
    except Exception as exc:
        fail(f"Dry-run report JSON cannot be parsed: {exc}")
    if report.get("method") != "json-validation-dry-run" or report.get("result") != "PASS":
        fail("Dry-run report method/result must be json-validation-dry-run/PASS")
    if report.get("source_backup_sha256", "").lower() != backup_digest:
        fail("Dry-run report source_backup_sha256 does not match the actual backup JSON")
    if report.get("source_backup_file") != backup_file.name:
        fail("Dry-run report source_backup_file does not match the actual backup JSON filename")
    if report.get("source_backup_bytes") != backup_bytes:
        fail("Dry-run report source_backup_bytes does not match the actual backup JSON size")
    if report.get("write_to_production") is not False or report.get("operational_data_modified") is not False:
        fail("Dry-run report must explicitly set write_to_production=false and operational_data_modified=false")
    required_checks = ("master_product", "transactions", "batch_and_stock", "tenant_isolation", "data_consistency")
    checks = report.get("checks", {})
    failed_checks = [key for key in required_checks if checks.get(key) != "PASS"]
    if failed_checks:
        fail("Dry-run report checks missing/not PASS: " + ", ".join(failed_checks))
    if report.get("tested_by") != backup.get("restore_verified_by") or report.get("tested_at") != backup.get("restore_tested_at"):
        fail("Dry-run report tester/timestamp do not match backup evidence")
    if json_ev.get("restore_mode") != "json-validation-dry-run" or json_ev.get("write_to_production") is not False:
        fail("Evidence must explicitly declare json-validation-dry-run and write_to_production=false")
    if "target_spreadsheet_id" in json_ev or "restore_target_spreadsheet_id" in json_ev:
        fail("JSON-only dry-run must not identify a spreadsheet restore target")

    return {
        "mode": "json-validation-dry-run",
        "backup_file": str(backup_file.relative_to(ROOT)),
        "backup_sha256": backup_digest,
        "backup_bytes": backup_bytes,
        "validation_report_file": str(report_file.relative_to(ROOT)),
        "validation_report_sha256": report_digest,
        "validation_report_bytes": report_bytes,
        "format": payload.get("format"),
        "format_version": payload.get("versiFormat"),
        "table_count": len(payload["data"]),
        "checks_reported_pass": list(required_checks),
        "checks_are_operator_reported": True,
        "remote_restore_performed": False,
    }


def check_backup(backup, args, evidence_path):
    required = ("environment", "backup_type", "backup_ref", "created_at", "verified_by", "restore_tested")
    missing = [k for k in required if k not in backup or (k != "restore_tested" and not backup.get(k))]
    if missing:
        fail("Backup evidence missing: " + ", ".join(missing))
    if backup["environment"] != "production":
        fail("Backup evidence environment must be production")
    if backup.get("production_identity_verified") is not True:
        fail("Backup evidence must set production_identity_verified=true after manual verification")
    if not args.production_identity_confirmed:
        fail("Production identity confirmation required; add --production-identity-confirmed only after manual verification")

    refs = backup.get("backup_ref")
    if not isinstance(refs, dict):
        fail("backup_ref must be an object containing production rollback references")
    check_gas_deployment_url(refs.get("gas_production_deployment_id"), "backup_ref.gas_production_deployment_id")
    if refs["gas_production_deployment_id"].rstrip("/") == args.staging_gas_deployment_id.rstrip("/"):
        fail("Production GAS deployment URL matches the supplied staging GAS URL")
    if not POSITIVE_INT.fullmatch(str(refs.get("gas_previous_version", ""))):
        fail("gas_previous_version must be the numeric Apps Script version, not an archive hash")
    if not HEX40.fullmatch(str(refs.get("pwa_previous_commit_sha", ""))):
        fail("pwa_previous_commit_sha must be a 40-character Git commit SHA, not an archive SHA-256")

    expected = {
        "gas_production_deployment_id": args.production_gas_deployment_id,
        "gas_previous_version": str(args.gas_previous_version),
        "pwa_previous_commit_sha": args.pwa_previous_commit.lower(),
    }
    for key, supplied in expected.items():
        actual = str(refs[key]).lower() if key.endswith("sha") else str(refs[key])
        if actual != supplied:
            fail(f"Backup evidence {key} does not match the explicitly supplied production rollback identity")

    if backup.get("backup_type") == "pre-deployment-full-json-backup":
        json_details = check_json_backup_evidence(backup, evidence_path)
    else:
        if backup.get("restore_tested") is not True or backup.get("restore_result") != "PASS":
            fail("Restore readiness must be explicitly tested and restore_result must be PASS")
        if backup.get("restore_test_environment") != "isolated-test-copy":
            fail("Non-JSON restore test must identify isolated-test-copy as its environment")
        if not backup.get("restore_verified_by") or not backup.get("restore_tested_at"):
            fail("Restore evidence must include restore_verified_by and restore_tested_at")
        components = backup.get("components")
        required_components = {"spreadsheet_data", "gas_previous_version", "pwa_previous_commit"}
        if not isinstance(components, list) or not required_components.issubset(set(components)):
            fail("Backup components must include spreadsheet_data, gas_previous_version, pwa_previous_commit")
        if not refs.get("spreadsheet_backup_id"):
            fail("backup_ref.spreadsheet_backup_id is required for non-JSON backup evidence")
        json_details = None

    return json_details


def prepare(args):
    m6_path = Path(args.m6_report)
    backup_path = Path(args.backup_evidence)
    m6 = read_json(m6_path)
    backup = read_json(backup_path)
    check_m6(m6)
    check_gas_deployment_url(args.production_gas_deployment_id, "--production-gas-deployment-id")
    check_gas_deployment_url(args.staging_gas_deployment_id, "--staging-gas-deployment-id")
    if not POSITIVE_INT.fullmatch(str(args.gas_previous_version)):
        fail("--gas-previous-version must be a numeric Apps Script version")
    if not HEX40.fullmatch(args.pwa_previous_commit):
        fail("--pwa-previous-commit must be a 40-character Git commit SHA")
    json_backup_details = check_backup(backup, args, backup_path)

    status_path = ROOT / "dist/deploy/DEPLOYMENT-STATUS.json"
    status = read_json(status_path)
    if status.get("overall_release_ready") is not True:
        fail("M4 deployment package is not release-ready")

    artifacts = {}
    for kind in ("gas", "pwa"):
        item = status.get("archives", {}).get(kind, {})
        archive_path = ROOT / item.get("path", "")
        if not archive_path.is_file():
            fail(f"{kind} archive missing: {archive_path}")
        digest = sha(archive_path)
        if digest != item.get("sha256"):
            fail(f"{kind} archive SHA-256 mismatch")
        with zipfile.ZipFile(archive_path) as archive:
            bad_member = archive.testzip()
            if bad_member:
                fail(f"{kind} archive CRC failure: {bad_member}")
        artifacts[kind] = {
            "path": str(archive_path.relative_to(ROOT)),
            "sha256": digest,
            "bytes": archive_path.stat().st_size,
        }

    manifest = {
        "stage": "M7 — Controlled Production Deployment & Post-Deployment Verification",
        "release_id": time.strftime("APOTEK-M7-%Y%m%d-%H%M%S", time.localtime()),
        "prepared_at": time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime()),
        "prepared_by": args.prepared_by,
        "deployment_performed": False,
        "production_approval": {
            "status": "AUTHORIZED_BY_OPERATOR" if args.approval_confirmed else "PENDING_OPERATOR_CONFIRMATION",
            "approved_by": args.approved_by if args.approval_confirmed else None,
        },
        "production_identity": {
            "verified": True,
            "verified_by": args.prepared_by,
            "gas_production_deployment_id": args.production_gas_deployment_id,
            "gas_previous_version": int(args.gas_previous_version),
            "gas_staging_deployment_id": args.staging_gas_deployment_id,
            "pwa_previous_commit_sha": args.pwa_previous_commit.lower(),
        },
        "m6": {"report": str(m6_path), "sha256": sha(m6_path), "summary": m6.get("summary", {})},
        "backup": backup,
        "json_backup_validation": json_backup_details,
        "artifacts": artifacts,
        "deployment_order": [
            "GAS backend versioned deployment",
            "PWA static deployment",
            "production smoke verification",
        ],
        "rollback_policy": {
            "gas": "Create a new deployment using the recorded previous Apps Script version; retain the current deployment until verification completes.",
            "pwa": "Revert the production Pages branch to the recorded 40-character Git commit SHA; do not delete history.",
            "data": "Restore spreadsheet backup only after explicit incident assessment; never automatically overwrite live data.",
        },
    }
    output = ROOT / "dist/m7/M7-RELEASE-MANIFEST.json"
    write_json(output, manifest)
    print(f"[PASS] M6 authorization validated: {m6.get('summary', {})}")
    if json_backup_details:
        print(f"[PASS] JSON backup parsed; SHA-256/size and dry-run report validated: {json_backup_details['backup_file']}")
        print("[PASS] JSON dry-run is explicitly no-write; operator-reported checks are not independently re-executed")
    else:
        print("[PASS] Backup and isolated restore evidence validated")
    print("[PASS] Production/staging GAS identities are distinct and explicitly matched")
    print("[PASS] GAS version and PWA Git commit formats validated")
    print("[PASS] GAS/PWA archive hashes and CRC validated")
    print(f"[PASS] Release manifest written: {output.relative_to(ROOT)}")
    if not args.approval_confirmed:
        print("[BLOCKED] Operator deployment approval not confirmed; no deployment performed.")
    else:
        print("[READY] Operator approval recorded; this tool still does not deploy.")
    return 0


def verify(args):
    evidence = read_json(args.evidence)
    required = [
        "production_login_admin", "production_login_cashier", "tenant_isolation", "master_product_read",
        "barcode_camera_desktop", "barcode_camera_mobile", "offline_product_lookup",
        "server_price_stock_validation", "sale_commit_once", "duplicate_request_protection",
        "stock_batch_fefo", "reports_and_stock_card", "session_persistence", "logout_and_session_expiry",
        "console_network_review", "system_integrity_check", "rollback_assets_available",
    ]
    tests = evidence.get("tests", {})
    missing = [key for key in required if tests.get(key) != "PASS"]
    if missing:
        fail("Post-deployment evidence incomplete/not PASS: " + ", ".join(missing))
    if evidence.get("environment") != "production" or not evidence.get("tested_by") or not evidence.get("tested_at"):
        fail("Evidence must include environment=production, tested_by and tested_at")
    if not evidence.get("gas_deployment_version") or not evidence.get("pwa_commit"):
        fail("Evidence must record GAS deployment version and PWA commit")
    if not POSITIVE_INT.fullmatch(str(evidence["gas_deployment_version"])):
        fail("gas_deployment_version must be the numeric Apps Script version")
    if not HEX40.fullmatch(str(evidence["pwa_commit"])):
        fail("pwa_commit must be a 40-character Git commit SHA")
    if evidence.get("critical_incidents") not in (0, "0", None):
        fail("Critical incidents reported; release cannot be marked verified")
    report = {
        "stage": "M7 — Post-Deployment Verification",
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime()),
        "production_verified": True,
        "deployment_performed_by_tool": False,
        "passed": len(required),
        "failed": 0,
        "evidence_file": str(args.evidence),
        "release_id": evidence.get("release_id"),
        "tests": tests,
    }
    output = ROOT / "dist/m7/M7-POSTDEPLOY-REPORT.json"
    write_json(output, report)
    print(f"[PASS] {len(required)} production checks explicitly PASS")
    print("[PASS] Production identity, numeric GAS version, Git commit and timestamp recorded")
    print(f"[PASS] Report written: {output.relative_to(ROOT)}")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    prepare_parser = sub.add_parser("prepare", help="validate M6, backup, production identity and release archives")
    prepare_parser.add_argument("--m6-report", default="dist/m6/M6-PREDEPLOY-REPORT.json")
    prepare_parser.add_argument("--backup-evidence", required=True)
    prepare_parser.add_argument("--prepared-by", required=True)
    prepare_parser.add_argument("--approval-confirmed", action="store_true")
    prepare_parser.add_argument("--approved-by", default="")
    prepare_parser.add_argument("--production-gas-deployment-id", required=True)
    prepare_parser.add_argument("--staging-gas-deployment-id", required=True)
    prepare_parser.add_argument("--gas-previous-version", required=True)
    prepare_parser.add_argument("--pwa-previous-commit", required=True)
    prepare_parser.add_argument("--production-identity-confirmed", action="store_true")

    verify_parser = sub.add_parser("verify", help="validate human-operated production post-deployment evidence")
    verify_parser.add_argument("--evidence", default="dist/m7/PRODUCTION-TEST-EVIDENCE.json")
    args = parser.parse_args()
    try:
        if args.cmd == "prepare":
            if args.approval_confirmed and not args.approved_by:
                fail("--approved-by is required with --approval-confirmed")
            if args.approval_confirmed and not args.production_identity_confirmed:
                fail("Cannot record release approval without --production-identity-confirmed")
            return prepare(args)
        return verify(args)
    except Exception as exc:
        print(f"[BLOCKED] {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
