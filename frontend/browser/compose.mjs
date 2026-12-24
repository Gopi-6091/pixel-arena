// Integration check: only use new, random Compose projects and disposable accounts.
import { chromium, expect } from "@playwright/test";
import { randomBytes } from "node:crypto";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const project = "arena-check-" + randomBytes(6).toString("hex");
const restored = project + "-restore";
const port = "18080";
const baseURL = "http://127.0.0.1:" + port;
const secret = randomBytes(24).toString("hex");
const adminSecret = randomBytes(24).toString("hex");
function compose(name, args, input) {
  return execFileSync(
    "docker",
    ["compose", "-f", "compose.yaml", "-p", name, ...args],
    {
      cwd: fileURLToPath(new URL("../../", import.meta.url)),
      env: { ...process.env, ARENA_PORT: port },
      input,
      stdio: ["pipe", "pipe", "inherit"],
      maxBuffer: 16 * 1024 * 1024,
    },
  );
}
const up = ["up", "-d", "--wait", "--wait-timeout", "75"];
const run = ["run", "--rm", "-T", "--no-deps", "api", "python", "-c"];
const browser = await chromium.launch();
async function login(name, password) {
  const page = await browser.newPage({ baseURL });
  page.setDefaultTimeout(10000);
  await page.goto("/login");
  await page.locator("#identifier").fill(name);
  await page.locator("#password").fill(password);
  await page.locator("#password").press("Enter");
  await expect(page).toHaveURL(
    baseURL + (name === "Operator" ? "/admin" : "/dashboard"),
  );
  return page;
}
const game = "/api/games/tic-tac-toe";
const button = (page, name) => page.getByRole("button", { name, exact: true });
async function record() {
  const page = await login("Nova", secret);
  const stats = await page.request.get(game + "/stats");
  expect(stats.status()).toBe(200);
  const data = await stats.json();
  await page.close();
  return data;
}
try {
  compose(project, [...up, "--build"]);
  compose(project, ["exec", "-T", "api", "alembic", "check"]);
  const anonymous = await browser.newPage({ baseURL });
  const client = anonymous.request;
  expect((await client.get(game + "/stats")).status()).toBe(401);
  for (const path of ["/api", "/api/unknown"]) {
    const missing = await client.get(path);
    expect(missing.status()).toBe(404);
    expect(missing.headers()["content-type"]).toContain("application/json");
  }
  for (const origin of ["https://example.test", "http://127.0.0.1:8000"]) {
    expect(
      (
        await client.post("/api/auth/logout", { headers: { Origin: origin } })
      ).status(),
    ).toBe(403);
  }
  const registration = await client.post("/api/auth/register", {
    headers: { Origin: baseURL },
    data: { username: "Nova", email: "nova@example.test", password: secret },
  });
  expect(registration.status()).toBe(201);
  console.log("PASS routing, origins and registration");
  const old = await login("Nova", secret);
  await old.reload();
  await expect(old.getByRole("heading", { name: /Welcome/ })).toBeVisible();
  const player = await login("Nova", secret);
  const cookies = await player.context().cookies();
  expect(
    cookies.some((c) => c.name === "arena_docker_" + port && c.httpOnly),
  ).toBe(true);
  for (const page of [old, player]) {
    await page.goto("/game");
    await page.reload();
    await button(page, "Hard").click();
    await button(page, "Start").click();
    if (page === old)
      await expect(page.getByRole("alert")).toContainText(
        "most recently signed-in",
      );
  }
  await expect(player.getByRole("status")).toHaveText("Your turn · X");
  expect((await old.request.get("/api/auth/me")).status()).toBe(401);
  for (let i = 1; i <= 5; i++) {
    await player
      .locator('.board .blank[aria-disabled="false"]')
      .first()
      .click();
    await expect(player.locator(".board .mark-X")).toHaveCount(i);
    if (await button(player, "Rematch").count()) break;
  }
  await expect(button(player, "Rematch")).toBeVisible();
  const stats = await (await player.request.get(game + "/stats")).json();
  expect(stats.losses + stats.draws).toBe(1);
  await button(player, "Log out").click();
  await expect(player.locator("#identifier")).toBeVisible();
  console.log("PASS deep links, cookie, newest session, game and logout");

  // Test-only fixture: feed a random secret through stdin, never process arguments.
  compose(
    project,
    [
      ...run,
      `
import sys
from app.accounts import bootstrap_admin
from app.database import make_engine
from app.schemas import NewAccount
bootstrap_admin(make_engine(),NewAccount(username="Operator",email="admin@example.test",password=sys.stdin.read()))
`,
    ],
    adminSecret,
  );
  const admin = await login("Operator", adminSecret);
  await button(admin, "Sessions").click();
  await expect(
    admin.getByText(/New game on another device/).first(),
  ).toBeVisible();
  console.log("PASS admin history");
  compose(project, [...up, "--force-recreate"]);
  expect(await record()).toEqual(stats);
  console.log("PASS container recreation preserves score");
  const backup = compose(project, [
    "exec",
    "-T",
    "api",
    "python",
    "-c",
    `
import sqlite3, os, sys
source = sqlite3.connect(os.environ["PIXEL_ARENA_DB"])
copy = sqlite3.connect(":memory:")
source.backup(copy)
sys.stdout.buffer.write(copy.serialize())
`,
  ]);
  if (process.argv.includes("--scan")) {
    execFileSync("sh", ["frontend/browser/scan-images.sh", project], {
      cwd: fileURLToPath(new URL("../../", import.meta.url)),
      stdio: "inherit",
      env: { ...process.env, ARENA_PORT: port },
    });
  }
  compose(project, ["down"]);
  compose(restored, ["build"]);
  compose(
    restored,
    [
      ...run,
      `
import os,sys
with open(os.environ["PIXEL_ARENA_DB"],"xb") as dest:
    dest.write(sys.stdin.buffer.read())
`,
    ],
    backup,
  );
  compose(restored, up);
  expect(await record()).toEqual(stats);
  console.log("PASS restore into fresh volume");
} finally {
  await browser.close();
  for (const name of [project, restored]) {
    compose(name, ["down", "--volumes", "--rmi", "local"]);
  }
}
