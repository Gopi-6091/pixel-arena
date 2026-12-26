// Disposable Stage 10 project only. Never log account secrets or invitation values.
import { chromium, expect } from "@playwright/test";
import { randomUUID } from "node:crypto";
const baseURL = "http://127.0.0.1:18081";
const browser = await chromium.launch();
const button = (p, name) => p.getByRole("button", { name, exact: true });
const link = (p, name) => p.getByRole("link", { name });
const status = (p, value) =>
  expect(p.getByRole("status")).toHaveText(value, { timeout: 8000 });
const players = [];
async function play(a, b) {
  for (const p of [a, b]) await button(p, "Ready to play").click();
  for (const p of [a, b]) await link(p, "Open cup match").click();
  for (const [n, cells] of [
    [1, 4, 2, 5, 3],
    [4, 1, 5, 2, 9, 3],
  ].entries()) {
    for (const [i, cell] of cells.entries()) {
      const p = [a, b][(n + i) % 2];
      await status(p, "Your turn");
      const target = button(p, "Cell " + cell + ", empty");
      if (p === a) {
        await target.focus();
        await p.keyboard.press("Enter");
      } else await target.tap();
    }
    if (!n) {
      await status(a, "You win!");
      await button(a, "Request rematch").click();
      await button(b, "Accept rematch").click();
      await status(b, "Your turn");
      await expect(button(b, "Cell 1, empty")).toBeFocused();
    }
  }
  await status(a, "Series won!");
  await status(b, "Series lost");
  await link(a, "View bracket").click();
  await link(b, "View bracket").click();
}
try {
  const passwords = [],
    names = [];
  for (let i = 0; i < 4; i++) {
    const p = await browser.newPage({
      baseURL,
      hasTouch: true,
      viewport: { width: i % 2 ? 375 : 1280, height: 800 },
    });
    p.setDefaultTimeout(10000);
    const username = "Cup" + randomUUID().slice(0, 8),
      password = randomUUID();
    passwords.push(password);
    names.push(username);
    for (const [action, data] of [
      ["register", { username, email: username + "@example.test", password }],
      ["login", { identifier: username, password }],
    ]) {
      const response = await p.request.post("/api/auth/" + action, {
        headers: { Origin: baseURL },
        data,
      });
      expect(response.ok()).toBeTruthy();
    }
    await p.goto("/dashboard");
    await link(p, "Cups & rankings").click();
    if (!i) await button(p, "Create cup").click();
    else {
      await p
        .getByLabel("Cup code")
        .fill(await players[0].locator(".invite").innerText());
      await button(p, "Join cup").click();
      await expect(p.getByText(/Bracket ·/)).toBeVisible();
    }
    players.push(p);
  }
  const [a, b, c, d] = players;
  await Promise.all([play(a, b), play(c, d)]);
  await play(a, c);
  await expect(a.getByText(/^Champion:/)).toBeVisible();
  await a.getByRole("checkbox").check();
  await expect(
    d.getByText(names[0] + " · 1 title", { exact: true }),
  ).toBeVisible();
  await a.getByRole("checkbox").uncheck();
  await expect(
    d.getByText(names[0] + " · 1 title", { exact: true }),
  ).toHaveCount(0);
  await a.goto("/history");
  await expect(a.getByRole("row")).toHaveCount(3);
  await a.evaluate(() => (document.documentElement.style.zoom = "200%"));
  expect(
    await a.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
  ).toBeTruthy();
  await a.evaluate(() => (document.documentElement.style.zoom = ""));
  await a.setViewportSize({ width: 320, height: 700 });
  await button(a, "Next move").focus();
  await a.keyboard.press("Enter");
  await status(a, "Move 1 of 6 · X on cell 4");
  expect(
    await a.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
  ).toBeTruthy();
  await b.goto("/profile");
  await b.getByLabel("Confirm current password").fill(passwords[1]);
  await button(b, "Generate recovery codes").click();
  await expect(b.locator("code")).toHaveCount(5);
  const code = await b.locator("code").first().textContent();
  await button(b, "Log out").click();
  await link(b, "Use recovery code").click();
  const replacement = randomUUID();
  await b.locator("[name=backup]").fill(code);
  for (const name of ["password", "confirm"])
    await b.locator("[name=" + name + "]").fill(replacement);
  await button(b, "Save password").click();
  await expect(b.getByRole("heading", { name: "Welcome back" })).toBeVisible();
  console.log(
    "PASS four accounts, two semifinals, final, opt-in/out, keyboard, touch, replay reflow and recovery",
  );
} finally {
  await browser.close();
}
