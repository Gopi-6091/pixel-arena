"""Run Stage 5 and export only fixed labels, counts and allowlisted outcomes."""

import json
import re
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
UI = ROOT.parent / "frontend"
PYTHON = sys.executable
ENGINES = ("Chromium", "WebKit", "Firefox")
CASES = {
    "registration": (
        "Registration & keyboard login",
        "Free sign-up returns to login",
        "Account created; both devices signed in",
    ),
    "navigation": (
        "Player navigation",
        "Refresh, profile, Back and game work",
        "Profile matched; game setup opened",
    ),
    "newest": (
        "Newest device",
        "Only the latest login can start",
        "Older start rejected; newer device continued",
    ),
    "local": (
        "Local match",
        "Win and rematch",
        "Winning line highlighted; rematch score retained",
    ),
    "solo": (
        "Solo levels",
        "Finish Easy, Normal and Hard",
        "Three results persisted after reload",
    ),
    "suspension": (
        "Player permissions & suspension",
        "Player cannot open admin; suspend remaining session",
        "Premium visible; dashboard redirect; login required",
    ),
    "setup": (
        "Account setup",
        "One-time link opens setup and clears fragment",
        "Password saved; new account signed in and out",
    ),
    "admin": (
        "Admin history",
        "Session and audit tabs show records",
        "Both lists populated; logout returned to Login",
    ),
    "resume": (
        "Resume protection",
        "Hide until revalidated",
        "Dashboard hidden, then restored with valid session",
    ),
    "expiry": (
        "Automatic expiry",
        "Return to Login without a click after 15 minutes",
        "Login at simulated +901 s; Back and reload stayed signed out",
    ),
    "privacy": (
        "Layout & privacy",
        "No overflow or secret exposure in checked surfaces",
        "Storage empty; no flagged console messages or URLs",
    ),
}
API = {
    "concurrent_winning_move_and_rematch": (
        "Duplicate winning move",
        "Score once and allow a fresh rematch",
        "One 200, one 409; one win and a new empty board",
    ),
    "game_idle_expiry_and_relogin": (
        "Mid-game expiry",
        "Moves renew idle time; passive checks do not",
        "401 at deadline; old round unavailable after login",
    ),
    "game_access_and_start": (
        "Game access",
        "Protect starts and revoke older sessions",
        "Access and session checks passed",
    ),
    "game_scores": (
        "Solo statistics",
        "Only completed solo games count",
        "Totals matched across logins",
    ),
    "concurrent_game_starts": (
        "Concurrent starts",
        "Only newest login succeeds",
        "Older login could not start",
    ),
    "contract_and_access": (
        "Registration and roles",
        "Free only; anonymous 401, player 403",
        "33 operations; invalid 422, duplicate 409, role checks matched",
    ),
    "links_and_revocation": (
        "Recovery and suspension",
        "Single use; no reactivation on reset",
        "Replacement and replay rejected; sessions revoked",
    ),
    "expiry": (
        "Absolute and idle limits",
        "15 min idle and 8 h maximum",
        "401 at both deadlines; expired duration 900 s",
    ),
    "origin_and_limits": (
        "Origin & throttling",
        "Reject untrusted writes and excess requests",
        "403 and 429 observed",
    ),
    "passive_deadline_and_renewal": (
        "Passive session checks",
        "No idle renewal on resume",
        "1 ms remaining, then 401; other device remained active",
    ),
    "private_match": (
        "Private match and rematch",
        "Reject illegal turns and swap marks after mutual consent",
        "Invalid moves rejected; win and draw retained across logins",
    ),
    "private_timeouts": (
        "Private room deadlines",
        "Expire invitations and abandoned rooms without scoring",
        "Late join rejected; passive sync did not extend login",
    ),
    "private_session_boundaries": (
        "Private session ownership",
        "Only the newest login may join",
        "Stale login denied; replacement session could not close the room",
    ),
    "replace_private_invite_and_presence": (
        "Invitation replacement and reconnect",
        "Invalidate the old code and clear the countdown on return",
        "Old code rejected; warning cleared; timeout awarded no points",
    ),
    "recovery_codes": (
        "Backup code rotation",
        "Require confirmation and invalidate old codes, links and sessions",
        "Both sessions revoked; code reuse and pending link rejected",
    ),
    "suspension_blocks_backup_reset": (
        "Suspended account recovery",
        "Prevent a backup code from bypassing suspension",
        "Recovery rejected with 422",
    ),
    "knockout_and_replays": (
        "Knockout cup and rival records",
        "Advance two semifinal winners and share titles only by consent",
        "One champion; opt-out removed ranking; replay order matched",
    ),
    "cup_expiry_and_cancellation": (
        "Cup expiry and cancellation",
        "Reject an expired invitation and close a cancelled lobby",
        "Late join returned 404; cancelled cup no longer visible",
    ),
    "solo_history_limit": (
        "Solo replay retention",
        "Keep 30 completed rounds and stop recording at victory",
        "31 rounds played; 30 retained; winning replay ended at move five",
    ),
    "history_and_audit_accuracy": (
        "History accuracy",
        "Duration stops at logout; only committed edits logged",
        "32 s; two audit records in expected order",
    ),
}
rows = []


def run(cwd, *args):
    print("Running", Path(args[0]).name, *args[1:], flush=True)
    return subprocess.run(
        args,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )


def record(group, title, expected, actual, status, width=None):
    rows.append(
        {
            "group": group,
            "title": title,
            "expected": expected,
            "actual": actual,
            "status": status,
            "width": width,
        }
    )


def suite(title, result):
    output = re.sub(r"\x1b\[[0-9;]*m", "", result.stdout)
    counts = re.findall(r"(\d+) passed", output)
    count = int(counts[-1]) if counts else 0
    ok = result.returncode == 0 and count > 0 and not re.search(r"\d+ skipped", output)
    record(
        "Suites",
        title,
        "All tests pass",
        f"{count} passed; exit {result.returncode}",
        "Pass" if ok else "Fail",
    )


def main():
    backend = run(ROOT, PYTHON, "-m", "pytest", "-v", "--color=no")
    suite("Pytest", backend)
    for key, (title, expected, actual) in API.items():
        match = re.search(
            r"::test_" + key + r" (PASSED|FAILED|ERROR|SKIPPED)", backend.stdout
        )
        status = {"PASSED": "Pass", "FAILED": "Fail", "ERROR": "Fail"}.get(
            match[1] if match else "", "Not run"
        )
        record("API", title, expected, actual if status == "Pass" else status, status)
    suite("Vitest", run(UI, "npm", "test"))
    build = run(UI, "npm", "run", "build")
    record(
        "Suites",
        "Production build",
        "Vite completes",
        f"Exit {build.returncode}",
        "Fail" if build.returncode else "Pass",
    )
    for engine in ENGINES:
        result = (
            None
            if build.returncode
            else run(ROOT, PYTHON, "demo.py", "--browser", engine.lower())
        )
        markers = set(result.stdout.splitlines()) if result else set()
        failed = False
        for width in (375, 1280):
            for key, (title, expected, actual) in CASES.items():
                if f"PASS {engine.lower()} {width} {key}" in markers:
                    status = "Pass"
                elif result and result.returncode and not failed:
                    status = "Fail"
                    actual = "Walkthrough stopped before checkpoint"
                    failed = True
                else:
                    status = actual = "Not run"
                record(engine, title, expected, actual, status, width)
        if result and result.returncode and not failed:
            record(engine, "Runner", "Clean exit", "Runner failed", "Fail")
    report = {"date": datetime.now(UTC).isoformat(timespec="seconds"), "rows": rows}
    (UI / "verification-results.js").write_text(
        "window.verification = " + json.dumps(report, indent=2) + ";\n"
    )
    passed = sum(row["status"] == "Pass" for row in rows)
    print(f"{passed}/{len(rows)} report checks passed. Open frontend/report.html")
    for row in rows:
        if row["status"] != "Pass":
            print(row["group"], row["width"], row["title"], row["status"])
    return int(passed != len(rows))


if __name__ == "__main__":
    sys.exit(main())
