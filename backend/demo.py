"""Run real loopback HTTP scenarios against an isolated temporary database."""

import os
import secrets
import socket
import subprocess
import sys
import time
from contextlib import contextmanager
from datetime import timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

import httpx2
from alembic import command
from alembic.config import Config

from app.accounts import bootstrap_admin
from app.database import ROOT, make_engine
from app.schemas import NewAccount

API = "http://127.0.0.1:18423"
UI = "http://127.0.0.1:15173"


@contextmanager
def server(args, cwd, url):
    with socket.socket() as probe:
        probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        probe.bind(("127.0.0.1", httpx2.URL(url).port))
    with subprocess.Popen(args, cwd=cwd, stdout=subprocess.DEVNULL) as process:
        try:
            for _ in range(100):
                if process.poll() is not None:
                    raise RuntimeError("Demo port unavailable")
                try:
                    if httpx2.get(url, timeout=1, trust_env=False).status_code == 200:
                        time.sleep(0.15)
                        if process.poll() is None:
                            break
                except httpx2.HTTPError:
                    pass
                time.sleep(0.05)
            else:
                raise RuntimeError("Server did not start")
            yield
        finally:
            process.terminate()


def call(client, method, path, status, body=None):
    response = client.request(method, "/api/" + path, json=body)
    data = response.json()
    summary = (
        data
        if isinstance(data, list)
        else {
            key: data[key]
            for key in (
                "message",
                "detail",
                "username",
                "role",
                "status",
                "plan",
                "total",
            )
            if key in data
        }
    )
    if "link" in data:
        summary = {"link": "[one-time link omitted]"}
    print(method, response.request.url.path, response.status_code, summary, flush=True)
    if response.status_code != status:
        raise RuntimeError("Unexpected status")
    return data


def scenarios(admin_secret):
    opts = {"base_url": API, "headers": {"Origin": UI}, "trust_env": False}
    with httpx2.Client(**opts) as player, httpx2.Client(**opts) as admin:
        call(player, "GET", "health", 200)
        call(player, "GET", "auth/me", 401)
        account = {
            "username": "NeonFox",
            "email": "fox@example.test",
            "password": secrets.token_urlsafe(),
        }
        call(player, "POST", "auth/register", 422, account | {"role": "admin"})
        user = call(player, "POST", "auth/register", 201, account)
        call(player, "POST", "auth/register", 409, account)
        call(
            player,
            "POST",
            "auth/login",
            401,
            {"identifier": "NeonFox", "password": secrets.token_urlsafe()},
        )
        credentials = {"identifier": "neonfox", "password": account["password"]}
        call(player, "POST", "auth/login", 200, credentials)
        call(player, "GET", "games", 200)
        call(player, "GET", "admin/users", 403)
        call(
            admin,
            "POST",
            "auth/login",
            200,
            {"identifier": "Operator", "password": admin_secret},
        )
        path = f"admin/users/{user['user_id']}"
        call(admin, "PATCH", path, 200, {"plan_id": 2})
        call(player, "GET", "auth/me", 200)
        call(admin, "PATCH", path, 200, {"status": "suspended"})
        call(player, "GET", "auth/me", 401)
        call(admin, "PATCH", path, 200, {"status": "active"})
        call(player, "POST", "auth/login", 200, credentials)
        call(player, "POST", "auth/logout", 200, {})
        call(player, "GET", "auth/me", 401)
        issued = call(admin, "POST", path + "/reset-password", 200, {})
        completion = {
            "token": issued["link"].split("#")[1],
            "password": secrets.token_urlsafe(),
        }
        call(player, "POST", "auth/complete-setup", 200, completion)
        call(player, "POST", "auth/complete-setup", 422, completion)
        call(admin, "GET", "admin/audit-logs", 200)


def browser_app():
    """Test-only factory: advance time only for the disposable walkthrough."""
    from app import sessions
    from app.main import app

    clock = Path(os.environ["ARENA_TEST_CLOCK"])
    real_now = sessions.now
    sessions.now = lambda: real_now() + timedelta(seconds=int(clock.read_text() or 0))
    return app


def main():
    with TemporaryDirectory() as folder:
        os.environ["PIXEL_ARENA_DB"] = str(Path(folder) / "demo.sqlite3")
        os.environ["PIXEL_ARENA_ORIGIN"] = UI
        command.upgrade(Config(str(ROOT / "alembic.ini")), "head")
        secret = secrets.token_urlsafe()
        engine = make_engine()
        bootstrap_admin(
            engine,
            NewAccount(
                username="Operator", email="operator@example.test", password=secret
            ),
        )
        engine.dispose()
        target = ["app.main:app"]
        if "--browser" in sys.argv:
            clock = Path(folder) / "seconds"
            clock.write_text("0")
            os.environ["ARENA_TEST_CLOCK"] = str(clock)
            target = ["demo:browser_app", "--factory"]
        with server(
            [
                sys.executable,
                "-m",
                "uvicorn",
                *target,
                "--port",
                "18423",
                "--no-access-log",
            ],
            ROOT,
            API + "/api/health",
        ):
            if "--browser" not in sys.argv:
                scenarios(secret)
                return
            frontend = ROOT.parent / "frontend"
            os.environ["PIXEL_API"] = API
            with server(
                [
                    "node",
                    "node_modules/vite/bin/vite.js",
                    "preview",
                    "--strictPort",
                    "--host",
                    "127.0.0.1",
                    "--port",
                    "15173",
                ],
                frontend,
                UI,
            ):
                subprocess.run(
                    [
                        "node",
                        "browser/preview.mjs",
                        sys.argv[2] if len(sys.argv) > 2 else "chromium",
                    ],
                    input=secret,
                    text=True,
                    check=True,
                    cwd=frontend,
                )


if __name__ == "__main__":
    main()
