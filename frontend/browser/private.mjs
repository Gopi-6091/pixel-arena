// Run only against the disposable local Compose project on port 18081.
import { chromium, firefox, webkit, expect } from "@playwright/test";
import { randomUUID } from "node:crypto";

const baseURL = "http://127.0.0.1:18081";
const engine = process.argv[2] || "chromium";
const browser = await { chromium, firefox, webkit }[engine].launch();
const click = (p, name) =>
  p.getByRole("button", { name, exact: true }).click({ timeout: 6000 });
try {
  const a = await browser.newPage({ baseURL });
  const b = await browser.newPage({
    baseURL,
    viewport: { width: 375, height: 800 },
  });
  for (const p of [a, b]) {
    const username = "Test" + randomUUID().slice(0, 8),
      password = randomUUID();
    const post = (path, data) =>
      p.request.post("/api/auth/" + path, {
        headers: { Origin: baseURL },
        data,
      });
    expect(
      (
        await post("register", {
          username,
          password,
          email: username + "@example.test",
        })
      ).ok(),
    ).toBeTruthy();
    await p.goto("/");
    await expect(p.getByRole("img", { name: /X wins/ })).toBeVisible();
    expect(
      await p.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBeTruthy();
    await p.getByRole("link", { name: "Log in to play" }).click();
    await p.waitForURL("**/login");
    await p.locator("[name=identifier]").fill(username);
    await p.locator("[name=password]").fill(password);
    if (p === a) {
      await click(p, "Log in");
      await p.getByText("Tic-Tac-Toe", { exact: false }).first().click();
      await p.getByText("Private match →").click();
      await click(a, "Create room");
      await expect(a.locator(".invite")).toBeVisible();
      await a.reload();
      await click(a, "Replace invitation");
      await expect(a.locator(".invite")).toBeVisible();
    } else {
      const code = await a.locator(".invite").innerText();
      await b.goto("/private#" + code);
      await b.waitForURL("**/login");
      await b.locator("[name=identifier]").fill(username);
      await b.locator("[name=password]").fill(password);
      await click(b, "Log in");
      await expect(b.getByLabel("Room code")).toHaveValue(code);
      await click(b, "Join room");
    }
  }
  if (engine === "chromium") {
    await expect(a.getByRole("status")).toHaveText("Your turn");
    await b.context().setOffline(true);
    await expect(a.getByText(/Opponent not responding/)).toBeVisible({
      timeout: 23000,
    });
    await b.context().setOffline(false);
    await expect(a.getByText(/Opponent not responding/)).toHaveCount(0, {
      timeout: 8000,
    });
    await expect(b.getByText(/Connection lost/)).toHaveCount(0);
  }
  for (const [i, cell] of [1, 4, 2, 5, 3].entries()) {
    const p = i % 2 ? b : a;
    await expect(p.getByRole("status")).toHaveText("Your turn");
    await click(p, "Cell " + cell + ", empty");
    if (i === 1) {
      await expect(b.getByRole("status")).toHaveText("Opponent’s turn");
      await b.reload();
    }
  }
  await expect(a.getByRole("status")).toHaveText("You win!");
  await expect(b.getByRole("status")).toHaveText("Opponent wins!");
  await click(a, "Request rematch");
  await click(b, "Accept rematch");
  await expect(b.getByRole("status")).toHaveText("Your turn");
  await expect(a.getByRole("status")).toHaveText("Opponent’s turn");
  expect(
    await b.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
  ).toBeTruthy();
  await click(b, "Leave room");
  await expect(a.getByText("Room closed or expired.")).toBeVisible();
  console.log(
    engine +
      " passed: preview, replacement, invite through login, refresh, win, swapped rematch, mobile width, leave.",
  );
} finally {
  await browser.close();
}
