window.verification = {
  "date": "2026-12-26T10:24:02+00:00",
  "rows": [
    {
      "group": "Suites",
      "title": "Pytest",
      "expected": "All tests pass",
      "actual": "42 passed; exit 0",
      "status": "Pass",
      "width": null
    },
    {
      "group": "API",
      "title": "Duplicate winning move",
      "expected": "Score once and allow a fresh rematch",
      "actual": "One 200, one 409; one win and a new empty board",
      "status": "Pass",
      "width": null
    },
    {
      "group": "API",
      "title": "Mid-game expiry",
      "expected": "Moves renew idle time; passive checks do not",
      "actual": "401 at deadline; old round unavailable after login",
      "status": "Pass",
      "width": null
    },
    {
      "group": "API",
      "title": "Game access",
      "expected": "Protect starts and revoke older sessions",
      "actual": "Access and session checks passed",
      "status": "Pass",
      "width": null
    },
    {
      "group": "API",
      "title": "Solo statistics",
      "expected": "Only completed solo games count",
      "actual": "Totals matched across logins",
      "status": "Pass",
      "width": null
    },
    {
      "group": "API",
      "title": "Concurrent starts",
      "expected": "Only newest login succeeds",
      "actual": "Older login could not start",
      "status": "Pass",
      "width": null
    },
    {
      "group": "API",
      "title": "Registration and roles",
      "expected": "Free only; anonymous 401, player 403",
      "actual": "33 operations; invalid 422, duplicate 409, role checks matched",
      "status": "Pass",
      "width": null
    },
    {
      "group": "API",
      "title": "Recovery and suspension",
      "expected": "Single use; no reactivation on reset",
      "actual": "Replacement and replay rejected; sessions revoked",
      "status": "Pass",
      "width": null
    },
    {
      "group": "API",
      "title": "Absolute and idle limits",
      "expected": "15 min idle and 8 h maximum",
      "actual": "401 at both deadlines; expired duration 900 s",
      "status": "Pass",
      "width": null
    },
    {
      "group": "API",
      "title": "Origin & throttling",
      "expected": "Reject untrusted writes and excess requests",
      "actual": "403 and 429 observed",
      "status": "Pass",
      "width": null
    },
    {
      "group": "API",
      "title": "Passive session checks",
      "expected": "No idle renewal on resume",
      "actual": "1 ms remaining, then 401; other device remained active",
      "status": "Pass",
      "width": null
    },
    {
      "group": "API",
      "title": "Private match and rematch",
      "expected": "Reject illegal turns and swap marks after mutual consent",
      "actual": "Invalid moves rejected; win and draw retained across logins",
      "status": "Pass",
      "width": null
    },
    {
      "group": "API",
      "title": "Private room deadlines",
      "expected": "Expire invitations and abandoned rooms without scoring",
      "actual": "Late join rejected; passive sync did not extend login",
      "status": "Pass",
      "width": null
    },
    {
      "group": "API",
      "title": "Private session ownership",
      "expected": "Only the newest login may join",
      "actual": "Stale login denied; replacement session could not close the room",
      "status": "Pass",
      "width": null
    },
    {
      "group": "API",
      "title": "Invitation replacement and reconnect",
      "expected": "Invalidate the old code and clear the countdown on return",
      "actual": "Old code rejected; warning cleared; timeout awarded no points",
      "status": "Pass",
      "width": null
    },
    {
      "group": "API",
      "title": "Backup code rotation",
      "expected": "Require confirmation and invalidate old codes, links and sessions",
      "actual": "Both sessions revoked; code reuse and pending link rejected",
      "status": "Pass",
      "width": null
    },
    {
      "group": "API",
      "title": "Suspended account recovery",
      "expected": "Prevent a backup code from bypassing suspension",
      "actual": "Recovery rejected with 422",
      "status": "Pass",
      "width": null
    },
    {
      "group": "API",
      "title": "Knockout cup and rival records",
      "expected": "Advance two semifinal winners and share titles only by consent",
      "actual": "One champion; opt-out removed ranking; replay order matched",
      "status": "Pass",
      "width": null
    },
    {
      "group": "API",
      "title": "Cup expiry and cancellation",
      "expected": "Reject an expired invitation and close a cancelled lobby",
      "actual": "Late join returned 404; cancelled cup no longer visible",
      "status": "Pass",
      "width": null
    },
    {
      "group": "API",
      "title": "Solo replay retention",
      "expected": "Keep 30 completed rounds and stop recording at victory",
      "actual": "31 rounds played; 30 retained; winning replay ended at move five",
      "status": "Pass",
      "width": null
    },
    {
      "group": "API",
      "title": "History accuracy",
      "expected": "Duration stops at logout; only committed edits logged",
      "actual": "32 s; two audit records in expected order",
      "status": "Pass",
      "width": null
    },
    {
      "group": "Suites",
      "title": "Vitest",
      "expected": "All tests pass",
      "actual": "17 passed; exit 0",
      "status": "Pass",
      "width": null
    },
    {
      "group": "Suites",
      "title": "Production build",
      "expected": "Vite completes",
      "actual": "Exit 0",
      "status": "Pass",
      "width": null
    },
    {
      "group": "Chromium",
      "title": "Registration & keyboard login",
      "expected": "Free sign-up returns to login",
      "actual": "Account created; both devices signed in",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "Chromium",
      "title": "Player navigation",
      "expected": "Refresh, profile, Back and game work",
      "actual": "Profile matched; game setup opened",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "Chromium",
      "title": "Newest device",
      "expected": "Only the latest login can start",
      "actual": "Older start rejected; newer device continued",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "Chromium",
      "title": "Local match",
      "expected": "Win and rematch",
      "actual": "Winning line highlighted; rematch score retained",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "Chromium",
      "title": "Solo levels",
      "expected": "Finish Easy, Normal and Hard",
      "actual": "Three results persisted after reload",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "Chromium",
      "title": "Player permissions & suspension",
      "expected": "Player cannot open admin; suspend remaining session",
      "actual": "Premium visible; dashboard redirect; login required",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "Chromium",
      "title": "Account setup",
      "expected": "One-time link opens setup and clears fragment",
      "actual": "Password saved; new account signed in and out",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "Chromium",
      "title": "Admin history",
      "expected": "Session and audit tabs show records",
      "actual": "Both lists populated; logout returned to Login",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "Chromium",
      "title": "Resume protection",
      "expected": "Hide until revalidated",
      "actual": "Dashboard hidden, then restored with valid session",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "Chromium",
      "title": "Automatic expiry",
      "expected": "Return to Login without a click after 15 minutes",
      "actual": "Login at simulated +901 s; Back and reload stayed signed out",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "Chromium",
      "title": "Layout & privacy",
      "expected": "No overflow or secret exposure in checked surfaces",
      "actual": "Storage empty; no flagged console messages or URLs",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "Chromium",
      "title": "Registration & keyboard login",
      "expected": "Free sign-up returns to login",
      "actual": "Account created; both devices signed in",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "Chromium",
      "title": "Player navigation",
      "expected": "Refresh, profile, Back and game work",
      "actual": "Profile matched; game setup opened",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "Chromium",
      "title": "Newest device",
      "expected": "Only the latest login can start",
      "actual": "Older start rejected; newer device continued",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "Chromium",
      "title": "Local match",
      "expected": "Win and rematch",
      "actual": "Winning line highlighted; rematch score retained",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "Chromium",
      "title": "Solo levels",
      "expected": "Finish Easy, Normal and Hard",
      "actual": "Three results persisted after reload",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "Chromium",
      "title": "Player permissions & suspension",
      "expected": "Player cannot open admin; suspend remaining session",
      "actual": "Premium visible; dashboard redirect; login required",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "Chromium",
      "title": "Account setup",
      "expected": "One-time link opens setup and clears fragment",
      "actual": "Password saved; new account signed in and out",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "Chromium",
      "title": "Admin history",
      "expected": "Session and audit tabs show records",
      "actual": "Both lists populated; logout returned to Login",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "Chromium",
      "title": "Resume protection",
      "expected": "Hide until revalidated",
      "actual": "Dashboard hidden, then restored with valid session",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "Chromium",
      "title": "Automatic expiry",
      "expected": "Return to Login without a click after 15 minutes",
      "actual": "Login at simulated +901 s; Back and reload stayed signed out",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "Chromium",
      "title": "Layout & privacy",
      "expected": "No overflow or secret exposure in checked surfaces",
      "actual": "Storage empty; no flagged console messages or URLs",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "WebKit",
      "title": "Registration & keyboard login",
      "expected": "Free sign-up returns to login",
      "actual": "Account created; both devices signed in",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "WebKit",
      "title": "Player navigation",
      "expected": "Refresh, profile, Back and game work",
      "actual": "Profile matched; game setup opened",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "WebKit",
      "title": "Newest device",
      "expected": "Only the latest login can start",
      "actual": "Older start rejected; newer device continued",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "WebKit",
      "title": "Local match",
      "expected": "Win and rematch",
      "actual": "Winning line highlighted; rematch score retained",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "WebKit",
      "title": "Solo levels",
      "expected": "Finish Easy, Normal and Hard",
      "actual": "Three results persisted after reload",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "WebKit",
      "title": "Player permissions & suspension",
      "expected": "Player cannot open admin; suspend remaining session",
      "actual": "Premium visible; dashboard redirect; login required",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "WebKit",
      "title": "Account setup",
      "expected": "One-time link opens setup and clears fragment",
      "actual": "Password saved; new account signed in and out",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "WebKit",
      "title": "Admin history",
      "expected": "Session and audit tabs show records",
      "actual": "Both lists populated; logout returned to Login",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "WebKit",
      "title": "Resume protection",
      "expected": "Hide until revalidated",
      "actual": "Dashboard hidden, then restored with valid session",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "WebKit",
      "title": "Automatic expiry",
      "expected": "Return to Login without a click after 15 minutes",
      "actual": "Login at simulated +901 s; Back and reload stayed signed out",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "WebKit",
      "title": "Layout & privacy",
      "expected": "No overflow or secret exposure in checked surfaces",
      "actual": "Storage empty; no flagged console messages or URLs",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "WebKit",
      "title": "Registration & keyboard login",
      "expected": "Free sign-up returns to login",
      "actual": "Account created; both devices signed in",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "WebKit",
      "title": "Player navigation",
      "expected": "Refresh, profile, Back and game work",
      "actual": "Profile matched; game setup opened",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "WebKit",
      "title": "Newest device",
      "expected": "Only the latest login can start",
      "actual": "Older start rejected; newer device continued",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "WebKit",
      "title": "Local match",
      "expected": "Win and rematch",
      "actual": "Winning line highlighted; rematch score retained",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "WebKit",
      "title": "Solo levels",
      "expected": "Finish Easy, Normal and Hard",
      "actual": "Three results persisted after reload",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "WebKit",
      "title": "Player permissions & suspension",
      "expected": "Player cannot open admin; suspend remaining session",
      "actual": "Premium visible; dashboard redirect; login required",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "WebKit",
      "title": "Account setup",
      "expected": "One-time link opens setup and clears fragment",
      "actual": "Password saved; new account signed in and out",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "WebKit",
      "title": "Admin history",
      "expected": "Session and audit tabs show records",
      "actual": "Both lists populated; logout returned to Login",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "WebKit",
      "title": "Resume protection",
      "expected": "Hide until revalidated",
      "actual": "Dashboard hidden, then restored with valid session",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "WebKit",
      "title": "Automatic expiry",
      "expected": "Return to Login without a click after 15 minutes",
      "actual": "Login at simulated +901 s; Back and reload stayed signed out",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "WebKit",
      "title": "Layout & privacy",
      "expected": "No overflow or secret exposure in checked surfaces",
      "actual": "Storage empty; no flagged console messages or URLs",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "Firefox",
      "title": "Registration & keyboard login",
      "expected": "Free sign-up returns to login",
      "actual": "Account created; both devices signed in",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "Firefox",
      "title": "Player navigation",
      "expected": "Refresh, profile, Back and game work",
      "actual": "Profile matched; game setup opened",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "Firefox",
      "title": "Newest device",
      "expected": "Only the latest login can start",
      "actual": "Older start rejected; newer device continued",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "Firefox",
      "title": "Local match",
      "expected": "Win and rematch",
      "actual": "Winning line highlighted; rematch score retained",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "Firefox",
      "title": "Solo levels",
      "expected": "Finish Easy, Normal and Hard",
      "actual": "Three results persisted after reload",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "Firefox",
      "title": "Player permissions & suspension",
      "expected": "Player cannot open admin; suspend remaining session",
      "actual": "Premium visible; dashboard redirect; login required",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "Firefox",
      "title": "Account setup",
      "expected": "One-time link opens setup and clears fragment",
      "actual": "Password saved; new account signed in and out",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "Firefox",
      "title": "Admin history",
      "expected": "Session and audit tabs show records",
      "actual": "Both lists populated; logout returned to Login",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "Firefox",
      "title": "Resume protection",
      "expected": "Hide until revalidated",
      "actual": "Dashboard hidden, then restored with valid session",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "Firefox",
      "title": "Automatic expiry",
      "expected": "Return to Login without a click after 15 minutes",
      "actual": "Login at simulated +901 s; Back and reload stayed signed out",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "Firefox",
      "title": "Layout & privacy",
      "expected": "No overflow or secret exposure in checked surfaces",
      "actual": "Storage empty; no flagged console messages or URLs",
      "status": "Pass",
      "width": 375
    },
    {
      "group": "Firefox",
      "title": "Registration & keyboard login",
      "expected": "Free sign-up returns to login",
      "actual": "Account created; both devices signed in",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "Firefox",
      "title": "Player navigation",
      "expected": "Refresh, profile, Back and game work",
      "actual": "Profile matched; game setup opened",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "Firefox",
      "title": "Newest device",
      "expected": "Only the latest login can start",
      "actual": "Older start rejected; newer device continued",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "Firefox",
      "title": "Local match",
      "expected": "Win and rematch",
      "actual": "Winning line highlighted; rematch score retained",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "Firefox",
      "title": "Solo levels",
      "expected": "Finish Easy, Normal and Hard",
      "actual": "Three results persisted after reload",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "Firefox",
      "title": "Player permissions & suspension",
      "expected": "Player cannot open admin; suspend remaining session",
      "actual": "Premium visible; dashboard redirect; login required",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "Firefox",
      "title": "Account setup",
      "expected": "One-time link opens setup and clears fragment",
      "actual": "Password saved; new account signed in and out",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "Firefox",
      "title": "Admin history",
      "expected": "Session and audit tabs show records",
      "actual": "Both lists populated; logout returned to Login",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "Firefox",
      "title": "Resume protection",
      "expected": "Hide until revalidated",
      "actual": "Dashboard hidden, then restored with valid session",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "Firefox",
      "title": "Automatic expiry",
      "expected": "Return to Login without a click after 15 minutes",
      "actual": "Login at simulated +901 s; Back and reload stayed signed out",
      "status": "Pass",
      "width": 1280
    },
    {
      "group": "Firefox",
      "title": "Layout & privacy",
      "expected": "No overflow or secret exposure in checked surfaces",
      "actual": "Storage empty; no flagged console messages or URLs",
      "status": "Pass",
      "width": 1280
    }
  ]
};
