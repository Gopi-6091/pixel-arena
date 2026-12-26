"""Check two independent clients using only the loopback HTTPS demo."""

import json
import secrets
import ssl
from http.cookiejar import CookieJar
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import HTTPCookieProcessor, HTTPSHandler, Request, build_opener

origin = "https://127.0.0.1:8443"
context = ssl.create_default_context(
    cafile=Path.home() / ".pixel-arena/tls-127.0.0.1/ca.pem"
)
context.verify_flags |= ssl.VERIFY_X509_STRICT


def call(client, route, data, site=origin):
    request = Request(
        origin + "/api/" + route,
        data=json.dumps(data).encode(),
        headers={"Content-Type": "application/json", "Origin": site},
    )
    try:
        return client.open(request, timeout=10)
    except HTTPError as error:
        return error


def player():
    client = build_opener(
        HTTPSHandler(context=context), HTTPCookieProcessor(CookieJar())
    )
    username = "Player" + secrets.token_hex(4)
    password = secrets.token_urlsafe()
    data = {
        "username": username,
        "password": password,
        "email": username + "@example.test",
    }
    assert call(client, "auth/register", data, "http://127.0.0.1:8080").code == 403
    assert call(client, "auth/register", data).code == 201
    response = call(
        client, "auth/login", {"identifier": username, "password": password}
    )
    assert response.code == 200
    assert all(
        x in response.headers["Set-Cookie"]
        for x in ["Secure", "HttpOnly", "__Host-", "Path=/", "SameSite=lax"]
    )
    return client


host, guest = player(), player()
base = "games/tic-tac-toe/private/"
invite = json.load(call(host, base + "create", {}))
game = json.load(call(guest, base + "join", {"code": invite["code"]}))
assert game["mark"] == "O"
key = {"room_id": game["room_id"], "number": 1}
assert call(host, base + "move", {**key, "cell": 0, "ply": 0}).code == 200
assert json.load(call(guest, base + "sync", {}))["board"] == "X........"
assert call(guest, base + "leave", key).code == 200
for client in (host, guest):
    assert call(client, "auth/logout", {}).code == 200
    assert call(client, base + "sync", {}).code == 401
print(
    "PASS strict TLS, foreign origin, secure cookies, two clients, move sync and logout"
)
