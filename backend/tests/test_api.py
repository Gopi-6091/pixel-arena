from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from secrets import token_urlsafe

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient

from app import sessions, tictactoe
from app.accounts import bootstrap_admin
from app.database import ROOT
from app.main import app
from app.schemas import NewAccount

ORIGIN = "http://127.0.0.1:5173"
HEADERS = {"Origin": ORIGIN}
AUTH = "/api/auth/"
USERS = "/api/admin/users"


@pytest.fixture
def clients(tmp_path, monkeypatch):
    monkeypatch.setenv("PIXEL_ARENA_DB", str(tmp_path / "api.sqlite3"))
    monkeypatch.setenv("PIXEL_ARENA_ORIGIN", ORIGIN)
    cfg = Config(str(ROOT / "alembic.ini"))
    command.upgrade(cfg, "41019ebed063")
    command.upgrade(cfg, "head")
    with TestClient(app, headers=HEADERS) as admin:
        secret = token_urlsafe()
        bootstrap_admin(
            app.state.engine,
            NewAccount(
                username="Operator", email="admin@example.test", password=secret
            ),
        )
        login(admin, "operator", secret)
        yield admin, TestClient(app, headers=HEADERS), TestClient(app, headers=HEADERS)


def login(client, name, secret, status=200):
    r = client.post(AUTH + "login", json={"identifier": name, "password": secret})
    assert r.status_code == status
    assert secret not in r.text
    if status == 200:
        cookie = r.headers["set-cookie"].lower()
        assert "httponly" in cookie and "samesite=lax" in cookie
    return r.json()


def register(client):
    data = {
        "username": "NeonFox",
        "email": "fox@example.test",
        "password": token_urlsafe(),
    }
    response = client.post(AUTH + "register", json=data)
    assert response.status_code == 201
    assert response.json()["plan"] == "Free" and response.json()["role"] == "player"
    assert "password" not in response.text
    assert client.get(AUTH + "me").status_code == 401
    return data


def test_contract_and_access(clients):
    admin, a, b = clients
    paths = a.get("/openapi.json").json()["paths"]
    assert sum(map(len, paths.values())) == 33
    for path, methods in paths.items():
        for operation in methods.values():
            public = path in {
                "/api/health",
                AUTH + "register",
                AUTH + "login",
                AUTH + "complete-setup",
                AUTH + "recover",
            }
            assert bool(operation.get("security")) != public
    assert a.get("/api/health").json() == {"message": "OK"}
    data = register(a)
    assert a.post(AUTH + "register", json=data).status_code == 409
    for extra in [{"role": "admin"}, {"plan_id": 2}, {"email": "bad"}]:
        r = a.post(AUTH + "register", json=data | extra)
        assert r.status_code == 422 and data["password"] not in r.text
    assert login(a, "Unknown", data["password"], 401) == login(
        a, "NeonFox", token_urlsafe(), 401
    )
    login(a, "NEONFOX", data["password"])
    login(b, data["email"], data["password"])
    assert a.get("/api/games").json()[0]["playable"] is True
    for path, methods in paths.items():
        if "/admin/" in path:
            for method in methods:
                url = path.replace("{user_id}", "2")
                assert a.request(method, url, json={}).status_code == 403
                assert (
                    TestClient(app, headers=HEADERS)
                    .request(method, url, json={})
                    .status_code
                    == 401
                )
    assert a.post(AUTH + "logout").status_code == 200
    assert a.get(AUTH + "me").status_code == 401
    assert b.get(AUTH + "me").status_code == 200
    assert (
        admin.get(USERS, params={"q": "FOX", "status": "active"}).json()["total"] == 1
    )
    assert admin.get(USERS, params={"page": 2}).json()["items"] == []
    assert admin.patch(USERS + "/1", json={"status": "suspended"}).status_code == 404
    assert admin.patch(USERS + "/2", json={"role": "admin"}).status_code == 422


def test_links_and_revocation(clients):
    admin, a, b = clients
    created = admin.post(
        USERS, json={"username": "Rookie", "email": "rookie@example.test"}
    ).json()
    url = USERS + "/" + str(created["user_id"])

    def issue():
        return admin.post(url + "/reset-password").json()["link"]

    def complete(link, expected):
        secret = token_urlsafe()
        r = a.post(
            AUTH + "complete-setup",
            json={"token": link.split("#")[1], "password": secret},
        )
        assert r.status_code == expected
        return secret

    login(a, "Rookie", token_urlsafe(), 401)
    assert admin.patch(url, json={"status": "active"}).status_code == 409
    replacement = issue()
    complete(created["link"], 422)
    secret = complete(replacement, 200)
    complete(replacement, 422)
    login(a, "Rookie", secret)
    login(b, "Rookie", secret)
    premium = admin.get("/api/admin/plans").json()[1]
    assert admin.patch(url, json={"plan_id": premium["plan_id"]}).status_code == 200
    assert b.get(AUTH + "me").json()["plan"] == "Premium"
    secret = complete(issue(), 200)
    for client in (a, b):
        assert client.get(AUTH + "me").status_code == 401
        login(client, "Rookie", secret)
    admin.patch(url, json={"status": "suspended"})
    secret = complete(issue(), 200)
    login(a, "Rookie", secret, 401)
    admin.patch(url, json={"status": "active"})
    assert all(c.get(AUTH + "me").status_code == 401 for c in (a, b))
    login(a, "Rookie", secret)
    for path in ("users", "sessions", "audit-logs"):
        response = admin.get("/api/admin/" + path)
        assert response.json()["total"] > 0
        assert all(
            key not in response.text
            for key in ["hash", "token", "/setup#", "password", "session_id"]
        )
    assert response.json()["items"][0]["action"] == "reactivated"


def test_expiry(clients, monkeypatch):
    admin, a, b = clients
    start = sessions.now()
    monkeypatch.setattr(sessions, "now", lambda: start + timedelta(minutes=minute))
    minute = 0
    data = register(a)
    login(a, "NeonFox", data["password"])
    login(b, "NeonFox", data["password"])
    link = admin.post(USERS + "/2/reset-password").json()["link"]
    minute = 14
    assert b.get(AUTH + "me").status_code == 200
    assert admin.get(AUTH + "me").status_code == 200
    minute = 15
    assert a.get(AUTH + "me").status_code == 401
    assert (
        a.post(
            AUTH + "complete-setup",
            json={"token": link.split("#")[1], "password": token_urlsafe()},
        ).status_code
        == 422
    )
    rows = admin.get("/api/admin/sessions").json()["items"]
    assert any(
        row["end_reason"] == "expired" and row["duration_seconds"] == 900
        for row in rows
    )
    for minute in range(24, 480, 10):
        assert b.get(AUTH + "me").status_code == 200
    minute = 479
    assert b.get(AUTH + "me").json()["remaining_ms"] == 60000
    minute = 480
    assert b.get(AUTH + "me").status_code == 401
    minute = 481
    assert b.get(AUTH + "me?renew=false").status_code == 401


def test_origin_and_limits(clients):
    admin, _a, _ = clients
    assert TestClient(app).post(AUTH + "login", json={}).status_code == 403
    assert (
        admin.post(
            AUTH + "logout", headers={"origin": "https://example.test"}
        ).status_code
        == 403
    )
    for path in [AUTH + "login", AUTH + "complete-setup", USERS + "/2/reset-password"]:
        for _ in range(10):
            admin.post(path, json={})
        assert admin.post(path, json={}).status_code == 429


def test_passive_deadline_and_renewal(clients, monkeypatch):
    _, a, b = clients
    stamp = sessions.now()
    monkeypatch.setattr(sessions, "now", lambda: stamp)
    data = register(a)
    for client in (a, b):
        login(client, "NeonFox", data["password"])
    passive = AUTH + "me?renew=false"
    stamp += timedelta(milliseconds=899999)
    result = a.get(passive).json()
    assert set(result) == {
        "user_id",
        "username",
        "email",
        "phone_number",
        "plan",
        "role",
        "status",
        "remaining_ms",
    }
    assert result["remaining_ms"] == 1
    assert b.get(AUTH + "me").json()["remaining_ms"] == 900000
    stamp += timedelta(milliseconds=1)
    assert a.get(passive).status_code == 401
    stamp += timedelta(seconds=1)
    assert a.get(AUTH + "me").status_code == 401
    assert b.get(passive).json()["remaining_ms"] == 898999


def test_history_and_audit_accuracy(clients, monkeypatch):
    admin, a, _ = clients
    stamp = sessions.now()
    monkeypatch.setattr(sessions, "now", lambda: stamp)
    data = register(a)
    login(a, "NeonFox", data["password"])
    stamp += timedelta(seconds=32)
    assert a.post(AUTH + "logout").status_code == 200
    stamp += timedelta(seconds=10)
    rows = admin.get("/api/admin/sessions").json()["items"]
    row = next(r for r in rows if r["username"] == "NeonFox")
    assert row["duration_seconds"] == 32 and row["end_reason"] == "logout"
    assert row["logout_at"] == row["ended_at"]
    assert (
        admin.patch(
            USERS + "/2", json={"plan_id": 2, "status": "suspended"}
        ).status_code
        == 200
    )
    assert admin.patch(USERS + "/2", json={"plan_id": 999}).status_code == 422
    audit = admin.get("/api/admin/audit-logs").json()["items"]
    assert [(r["admin_id"], r["target_user_id"], r["action"]) for r in audit] == [
        (1, 2, "suspended"),
        (1, 2, "plan_changed"),
    ]


GAME = "/api/games/tic-tac-toe"
ROUNDS = GAME + "/rounds"
LOCAL = {"mode": "local"}
SOLO = {"mode": "solo", "difficulty": "normal"}


def move(client, game, cell):
    return client.post(
        f"{ROUNDS}/{game['round_id']}/moves",
        json={"cell": cell, "ply": 9 - game["board"].count(".")},
    )


def test_game_access_and_start(clients, monkeypatch):
    admin, old, new = clients
    for url in (GAME + "/stats", "/api/games", AUTH + "me"):
        assert old.get(url).status_code == 401
    assert old.post(ROUNDS, json=LOCAL).status_code == 401
    assert (
        old.post(ROUNDS + "/missing/moves", json={"cell": 1, "ply": 0}).status_code
        == 401
    )
    data = register(old)
    fixed = sessions.now()
    monkeypatch.setattr(sessions, "now", lambda: fixed)
    login(old, "NeonFox", data["password"])
    login(new, "NeonFox", data["password"])
    assert old.get(GAME + "/stats").status_code == 200
    assert old.post(ROUNDS, json=LOCAL).status_code == 409
    assert new.post(ROUNDS, json=SOLO | {"difficulty": "invalid"}).status_code == 422
    assert old.get(AUTH + "me").status_code == 200
    assert new.post(ROUNDS, json=LOCAL).status_code == 201
    assert old.get(AUTH + "me").status_code == 401
    rows = admin.get("/api/admin/sessions").json()["items"]
    assert sum(r["end_reason"] == "game_start" for r in rows) == 1
    game = admin.post(ROUNDS, json=LOCAL).json()
    assert move(new, game, 0).status_code == 404
    assert move(admin, game, 0).status_code == 200
    login(old, "NeonFox", data["password"])
    assert new.post(ROUNDS, json=LOCAL).status_code == 409
    assert old.post(ROUNDS, json=LOCAL).status_code == 201
    assert new.get(AUTH + "me").status_code == 401


def test_game_scores(clients, monkeypatch):
    admin, a, b = clients
    data = register(a)
    login(a, "NeonFox", data["password"])
    empty = {"wins": 0, "draws": 0, "losses": 0}
    local = a.post(ROUNDS, json=LOCAL).json()
    assert move(a, local, 9).status_code == 422
    after = move(a, local, 0).json()
    assert move(a, local, 1).status_code == 409
    assert move(a, after, 0).status_code == 409
    for cell in (3, 1, 4, 2):
        after = move(a, after, cell).json()
    assert after["line"] == [0, 1, 2] and after["stats"] == empty
    assert move(a, after, 5).status_code == 404
    abandoned = a.post(ROUNDS, json=SOLO).json()
    assert admin.patch(USERS + "/2", json={"plan_id": 2}).status_code == 200
    for level, turns, expected in [
        ("easy", [0, 3, 1, 4, 2], "X"),
        ("normal", [0, 3, 1, 4, 8, 5], "O"),
        ("hard", [0, 1, 2, 4, 3, 5, 7, 6, 8], "draw"),
    ]:
        replies = iter(turns[1::2])
        monkeypatch.setattr(
            tictactoe, "computer", lambda *_, replies=replies: next(replies)
        )
        game = a.post(ROUNDS, json=SOLO | {"difficulty": level}).json()
        for cell in turns[::2]:
            previous = game
            game = move(a, game, cell).json()
        assert game["result"] == expected
        assert move(a, previous, cell).status_code == 409
    assert move(a, abandoned, 1).status_code == 404
    assert a.post(AUTH + "logout").status_code == 200
    login(b, "NeonFox", data["password"])
    assert b.get(GAME + "/stats").json() == {"wins": 1, "draws": 1, "losses": 1}
    assert admin.get(GAME + "/stats").json() == empty


def test_concurrent_game_starts(clients):
    admin, a, b = clients
    data = register(a)
    login(a, "NeonFox", data["password"])
    login(b, "NeonFox", data["password"])
    with ThreadPoolExecutor(max_workers=2) as pool:
        old, new = pool.map(lambda client: client.post(ROUNDS, json=LOCAL), [a, b])
    assert old.status_code in (401, 409) and new.status_code == 201
    assert move(b, new.json(), 4).status_code == 200
    assert admin.get(AUTH + "me").status_code == 200


def test_concurrent_winning_move_and_rematch(clients, monkeypatch):
    _, player, _ = clients
    account = register(player)
    login(player, account["username"], account["password"])
    monkeypatch.setattr(tictactoe, "choice", min)
    easy = {"mode": "solo", "difficulty": "easy"}
    game = player.post(ROUNDS, json=easy).json()
    for cell in (3, 4):
        game = move(player, game, cell).json()
    assert game["board"] == "OO.XX...."
    with ThreadPoolExecutor(max_workers=2) as pool:
        replies = list(pool.map(lambda cell: move(player, game, cell), [5, 5]))
    assert sorted(r.status_code for r in replies) == [200, 409]
    won = next(r.json() for r in replies if r.status_code == 200)
    assert won["result"] == "X" and won["line"] == [3, 4, 5]
    rematch = player.post(ROUNDS, json=easy).json()
    assert rematch["round_id"] != game["round_id"]
    assert rematch["board"] == "........." and rematch["result"] is None
    assert rematch["stats"] == won["stats"] == {"wins": 1, "losses": 0, "draws": 0}
    assert move(player, rematch, 3).status_code == 200


def test_game_idle_expiry_and_relogin(clients, monkeypatch):
    _, player, _ = clients
    stamp = sessions.now()
    monkeypatch.setattr(sessions, "now", lambda: stamp)
    account = register(player)
    login(player, account["username"], account["password"])
    game = player.post(ROUNDS, json=SOLO).json()
    stamp += timedelta(minutes=14)
    game = move(player, game, 4).json()
    stamp += timedelta(minutes=14)
    assert player.get(AUTH + "me?renew=false").json()["remaining_ms"] == 60000
    stamp += timedelta(minutes=1)
    cell = game["board"].index(".")
    assert move(player, game, cell).status_code == 401
    assert player.post(ROUNDS, json=SOLO).status_code == 401
    login(player, account["username"], account["password"])
    assert move(player, game, cell).status_code == 404
    fresh = player.post(ROUNDS, json=SOLO).json()
    assert fresh["stats"] == {"wins": 0, "losses": 0, "draws": 0}
    assert fresh["board"] == "........."


PRIVATE = "/api/games/tic-tac-toe/private/"


def room(client, action="sync", status=200, **data):
    response = client.post(PRIVATE + action, json=data)
    assert response.status_code == status
    return response.json()


def test_private_match(clients):
    a, b, other = clients
    room(b, status=401)
    user = register(b)
    login(b, user["username"], user["password"])
    invitation = room(a, "create", 201)
    code = invitation["code"]
    room(a, "join", 409, code=code)
    game = room(b, "join", code=code.lower())
    assert game["mark"] == "O" and not game["code"]
    key = {"room_id": game["room_id"], "number": 1}
    room(b, "move", 409, **key, cell=0, ply=0)
    room(a, "rematch", 409, **key)
    for ply, cell in enumerate([0, 3, 1, 4, 2]):
        game = room([a, b][ply % 2], "move", **key, cell=cell, ply=ply)
        if not ply:
            room(b, "move", 409, **key, cell=0, ply=1)
            room(b, "move", 409, **key, cell=3, ply=0)
    assert game["stats"]["wins"] == room(b)["stats"]["losses"] == 1
    room(a, "move", 409, **key, cell=2, ply=4)
    for _ in range(2):
        assert room(a, "rematch", **key)["requested"]
    assert room(b)["invited"]
    assert room(b, "rematch", **key)["mark"] == "X"
    room(b, "move", 409, **key, cell=0, ply=0)
    key["number"] = 2
    for ply, cell in enumerate([0, 1, 2, 4, 3, 5, 7, 6, 8]):
        room([b, a][ply % 2], "move", **key, cell=cell, ply=ply)
    assert room(a)["stats"] == {"wins": 1, "losses": 0, "draws": 1}
    room(b, "leave", **key)
    assert not room(a)["room_id"]
    room(b, "join", 404, code=code)
    login(other, user["username"], user["password"])
    assert room(other)["stats"] == {"wins": 0, "losses": 1, "draws": 1}
    assert not any(other.get("/api/games/tic-tac-toe/stats").json().values())


def test_private_timeouts(clients, monkeypatch):
    a, b, _ = clients
    user = register(b)
    login(b, user["username"], user["password"])
    now = sessions.now()
    monkeypatch.setattr(sessions, "now", lambda: now)
    code = room(a, "create", 201)["code"]
    now += timedelta(minutes=10)
    room(b, "join", 404, code=code)
    code = room(a, "create", 201)["code"]
    room(b, "join", code=code)
    now += timedelta(minutes=4)
    assert room(a)["joined"]
    now += timedelta(minutes=1)
    assert not room(a)["room_id"]
    assert not any(room(b)["stats"].values())
    now += timedelta(minutes=10)
    room(a, status=401)


def test_private_session_boundaries(clients):
    host, old, newest = clients
    user = register(old)
    for client in (old, newest):
        login(client, user["username"], user["password"])
    invite = room(host, "create", 201)
    code = invite["code"]
    room(old, "join", 409, code=code)
    assert not room(host)["joined"]
    room(newest, "join", code=code)
    room(old, status=401)
    login(old, user["username"], user["password"])
    room(old, status=409)
    room(old, "leave", 409, room_id=invite["room_id"], number=1)
    assert room(host)["joined"]
    newest.post(AUTH + "logout")
    assert not room(host)["room_id"]
    assert not any(room(old)["stats"].values())


def test_replace_private_invite_and_presence(clients, monkeypatch):
    host, guest, _ = clients
    user = register(guest)
    login(guest, user["username"], user["password"])
    now = sessions.now()
    monkeypatch.setattr(sessions, "now", lambda: now)
    first = room(host, "create", 201)
    key = {"room_id": first["room_id"], "number": 1}
    now += timedelta(seconds=30)
    assert room(host)["invite_seconds"] == 570
    assert room(host)["code"] is None
    room(guest, "replace", 409, **key)
    second = room(host, "replace", **key)
    assert second["invite_seconds"] == 600
    room(host, "replace", 409, **key)
    room(guest, "join", 404, code=first["code"])
    room(guest, "join", code=second["code"])
    key["room_id"] = second["room_id"]
    for player in (host, guest):
        room(player, "replace", 409, **key)
    now += timedelta(seconds=15)
    assert room(host)["reconnect_seconds"] == 285
    room(guest)
    assert room(host)["reconnect_seconds"] is None
    now += timedelta(seconds=300)
    assert not room(host)["room_id"]
    assert not any(room(guest)["stats"].values())


def test_recovery_codes(clients):
    admin, a, b = clients
    account = register(a)
    for client in (a, b):
        profile = login(client, account["username"], account["password"])
    path = AUTH + "recovery-codes"
    assert a.post(path, json={"password": token_urlsafe()}).status_code == 403
    first, second = [
        a.post(path, json={"password": account["password"]}).json()["codes"]
        for _ in range(2)
    ]
    assert len(set(second)) == 5
    password = token_urlsafe()

    def reset(code):
        return a.post(AUTH + "recover", json={"code": code, "password": password})

    assert reset(first[0]).status_code == 422
    link = admin.post(USERS + f"/{profile['user_id']}/reset-password", json={}).json()[
        "link"
    ]
    response = reset(second[0])
    assert response.status_code == 200 and password not in response.text
    for client in (a, b):
        assert client.get(AUTH + "me").status_code == 401
    assert reset(second[0]).status_code == reset(second[1]).status_code == 422
    assert (
        a.post(
            AUTH + "complete-setup",
            json={"token": link.split("#")[-1], "password": token_urlsafe()},
        ).status_code
        == 422
    )
    login(a, account["username"], password)


CUPS = "/api/games/tic-tac-toe/cups"
HISTORY = "/api/games/tic-tac-toe/history"


def series(a, b):
    game = room(a)
    key = {"room_id": game["room_id"], "number": 1}
    assert game["mark"] == "X"
    for i, cells in enumerate(([0, 3, 1, 4, 2], [3, 0, 4, 1, 8, 2])):
        for ply, cell in enumerate(cells):
            room((a, b)[(ply + i) % 2], "move", **key, cell=cell, ply=ply)
        if not i:
            room(a, "rematch", **key)
            room(b, "rematch", **key)
            key["number"] += 1
    assert room(a)["series"]["wins"] == 2
    room(b, "rematch", 409, **key)


def test_knockout_and_replays(clients):
    a, b, c = clients
    d = TestClient(app, headers=HEADERS)
    for client, name in zip((b, c, d), ("Beta", "Gamma", "Delta")):
        secret = token_urlsafe()
        assert (
            client.post(
                AUTH + "register",
                json={
                    "username": name,
                    "email": name + "@example.test",
                    "password": secret,
                },
            ).status_code
            == 201
        )
        login(client, name, secret)
    cup = a.post(CUPS + "/create").json()
    key = {"cup_id": cup["cup_id"]}
    assert b.post(CUPS + "/ready", json=key).status_code == 409
    for client in (b, c, d):
        assert (
            client.post(CUPS + "/join", json={"code": cup["code"]}).status_code == 200
        )
    assert b.post(CUPS + "/cancel", json=key).status_code == 403

    def play(host, guest):
        assert host.post(CUPS + "/ready", json=key).json()["ready"]
        assert guest.post(CUPS + "/ready", json=key).json()["playing"]
        series(host, guest)

    assert a.post(CUPS + "/ready", json=key).json()["ready"]
    assert not a.post(CUPS + "/ready", json={**key, "ready": False}).json()["ready"]
    play(a, b)
    assert not c.get(HISTORY).json()["games"]
    assert not b.get(CUPS).json()["eligible"]
    play(c, d)
    play(a, c)
    assert d.get(CUPS).json()["champion"] == "Operator"
    assert d.get(CUPS).json()["leaders"] == []
    assert a.post(CUPS + "/consent", json={"visible": True}).json()["leaders"] == [
        {"name": "Operator", "titles": 1}
    ]
    assert not a.post(CUPS + "/consent", json={"visible": False}).json()["leaders"]
    data = a.get(HISTORY).json()
    assert len(data["games"]) == 4
    assert data["games"][0]["moves"] == "304182"
    assert data["games"][0]["mark"] == "O"
    assert [r["wins"] for r in data["rivals"]] == [2, 2]


def test_solo_history_limit(clients, monkeypatch):
    a, b, _ = clients
    monkeypatch.setattr(tictactoe, "choice", min)
    for _ in range(31):
        game = a.post(ROUNDS, json={"mode": "solo", "difficulty": "easy"}).json()
        for cell in (3, 4, 5):
            game = move(a, game, cell).json()
    data = a.get(HISTORY).json()
    assert len(data["games"]) == 30
    assert data["games"][0]["moves"] == "30415"
    assert not data["rivals"]
    assert b.get(HISTORY).status_code == 401


def test_cup_expiry_and_cancellation(clients, monkeypatch):
    a, b, _ = clients
    data = register(b)
    login(b, data["username"], data["password"])
    now = sessions.now()
    monkeypatch.setattr(sessions, "now", lambda: now)
    first = a.post(CUPS + "/create").json()
    now += timedelta(minutes=10)
    assert b.post(CUPS + "/join", json={"code": first["code"]}).status_code == 404
    second = a.post(CUPS + "/create").json()
    assert b.post(CUPS + "/join", json={"code": second["code"]}).status_code == 200
    assert (
        a.post(CUPS + "/cancel", json={"cup_id": second["cup_id"]}).status_code == 200
    )
    assert b.get(CUPS).json()["cup_id"] is None


def test_suspension_blocks_backup_reset(clients):
    admin, a, _ = clients
    data = register(a)
    user = login(a, data["username"], data["password"])
    code = a.post(AUTH + "recovery-codes", json={"password": data["password"]}).json()[
        "codes"
    ][0]
    assert (
        admin.patch(
            USERS + "/" + str(user["user_id"]), json={"status": "suspended"}
        ).status_code
        == 200
    )
    assert (
        a.post(
            AUTH + "recover", json={"code": code, "password": token_urlsafe()}
        ).status_code
        == 422
    )
