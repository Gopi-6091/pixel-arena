import { chromium, firefox, webkit, expect } from "@playwright/test";
import { randomBytes } from "node:crypto";
import { readFileSync, writeFileSync } from "node:fs";

const adminSecret = readFileSync(0, "utf8");
const engine = process.argv[2];
const browser = await { chromium, firefox, webkit }[engine].launch();
let offset = 0;
function passed(width, scenario) {
  console.log("PASS", engine, width, scenario);
}
const baseURL = "http://127.0.0.1:15173";
const button = (page, name) => page.getByRole("button", { name, exact: true });
const fill = (page, id, value) => page.locator("#" + id).fill(value);
async function check(page) {
  await page.evaluate(() => document.fonts.ready);
  expect(
    await page.evaluate(() => [
      document.documentElement.scrollWidth <= innerWidth,
      localStorage.length,
      sessionStorage.length,
      document.cookie,
    ]),
  ).toEqual([true, 0, 0, ""]);
}
async function login(page, name, secret) {
  await page.goto("/login");
  await fill(page, "identifier", name);
  await page.keyboard.press("Tab");
  await expect(page.locator("#password")).toBeFocused();
  await fill(page, "password", secret);
  await page.keyboard.press("Enter");
}
try {
  for (const width of [375, 1280]) {
    const secret = randomBytes(24).toString("hex");
    const name = "Nova" + width;
    const errors = [];
    const pages = await Promise.all(
      [1, 2, 3].map(() =>
        browser.newPage({
          baseURL,
          hasTouch: width === 375,
          viewport: { width, height: 800 },
        }),
      ),
    );
    const [player, other, admin] = pages;
    for (const page of pages) {
      page.setDefaultTimeout(9000);
      page.on("pageerror", () => errors.push("page error"));
      page.on("console", (m) => {
        if ([secret, adminSecret, "/setup#"].some((v) => m.text().includes(v)))
          errors.push("console");
      });
      page.on("request", (r) => {
        if (
          !r.url().startsWith(baseURL + "/") ||
          [secret, adminSecret, "/setup#"].some((v) => r.url().includes(v))
        )
          errors.push("URL");
      });
    }
    await player.goto("/admin");
    await expect(player.locator("#identifier")).toBeVisible();
    await player.getByText("Create account").click();
    await fill(player, "username", name);
    await fill(player, "email", name + "@example.test");
    await fill(player, "password", secret);
    await fill(player, "confirm", secret);
    await check(player);
    await button(player, "Register").click();
    await expect(player.getByRole("status")).toContainText("Account created");
    for (const page of [player, other]) {
      await login(page, name, secret);
      await expect(page.locator("h1")).toContainText(name);
      await check(page);
    }
    passed(width, "registration");
    await player.reload();
    await player.getByText("View profile").click();
    await expect(player.locator("main")).toContainText(
      name.toLowerCase() + "@example.test",
    );
    await player.goBack();
    await player.getByRole("link", { name: "Tic-Tac-Toe" }).click();
    await button(player, "Hard").click();
    await button(player, "Start").click();
    await expect(player.getByRole("alert")).toContainText(
      "most recently signed-in",
    );
    await player.reload();
    await expect(button(player, "Start")).toBeVisible();
    passed(width, "navigation");
    await login(admin, "Operator", adminSecret);
    await admin.getByRole("searchbox").fill(name);
    await admin
      .getByLabel("Plan for " + name)
      .selectOption({ label: "Premium" });
    await expect(admin.getByLabel("Plan for " + name)).toHaveValue("2");
    await check(admin);
    await other.reload();
    await expect(other.locator("main")).toContainText("Premium");
    await other.goto("/admin");
    await expect(other.locator("h1")).toContainText(name);
    await expect(other).toHaveURL(baseURL + "/dashboard");
    await other.getByRole("link", { name: "Tic-Tac-Toe" }).click();
    await button(other, "Two players").click();
    await check(other);
    await button(other, "Start").click();
    await expect(other.getByRole("status")).toHaveText("X to play");
    await player.reload();
    await expect(player.locator("#identifier")).toBeVisible();
    passed(width, "newest");
    for (const [index, cell] of [1, 4, 2, 5, 3].entries()) {
      const square = button(other, "Cell " + cell + ", empty");
      if (index === 0) await square.press("Enter");
      else if (width === 375) await square.tap();
      else await square.click();
      await expect(
        button(other, "Cell " + cell + ", " + (index % 2 ? "O" : "X")),
      ).toBeVisible();
    }
    await expect(other.getByRole("status")).toHaveText("X wins!");
    await expect(other.locator(".winning")).toHaveCount(3);
    await check(other);
    await button(other, "Rematch").click();
    await expect(other.locator(".board .blank")).toHaveCount(9);
    await expect(other.locator(".scores strong")).toHaveText(["1", "0", "0"]);
    await button(other, "Leave round").click();
    await expect(other.locator(".scores strong")).toHaveText(["0", "0", "0"]);
    passed(width, "local");
    await button(other, "Solo").click();
    for (const level of ["Easy", "Normal", "Hard"]) {
      await button(other, level).click();
      await button(other, "Start").click();
      await expect(other.getByRole("status")).toHaveText("Your turn · X");
      for (let turn = 0; turn < 5; turn++) {
        const square = other
          .locator(".board .blank[aria-disabled=false]")
          .first();
        await square.click();
        await expect(other.locator(".board .mark-X")).toHaveCount(turn + 1);
        if (await button(other, "Rematch").count()) break;
      }
      await expect(button(other, "Rematch")).toBeVisible();
      if (level === "Hard")
        await expect(other.getByRole("status")).not.toHaveText("You win!");
      await button(other, "Change mode").click();
    }
    await other.reload();
    await expect
      .poll(async () =>
        (await other.locator(".scores strong").allTextContents()).reduce(
          (sum, n) => sum + Number(n),
          0,
        ),
      )
      .toBe(3);
    passed(width, "solo");
    await button(admin, "Suspend").click();
    await expect(button(admin, "Reactivate")).toBeVisible();
    for (const page of [player, other]) {
      await page.reload();
      await expect(page.locator("#identifier")).toBeVisible();
    }
    passed(width, "suspension");
    await button(admin, "Reactivate").click();
    await expect(button(admin, "Suspend")).toBeVisible();
    await button(admin, "Add player").click();
    await fill(admin, "username", "New" + width);
    await fill(admin, "email", "new" + width + "@example.test");
    await button(admin, "Create player").click();
    const link = await admin.locator("#handoff").inputValue();
    await player.goto(link);
    await fill(player, "password", secret);
    expect(player.url() === baseURL + "/setup").toBe(true);
    await fill(player, "confirm", secret);
    await button(player, "Save password").click();
    await expect(player.getByRole("status")).toContainText("Password saved");
    await login(player, "New" + width, secret);
    await button(player, "Log out").click();
    await expect(player.locator("#identifier")).toBeVisible();
    passed(width, "setup");
    for (const tab of ["Sessions", "Audit log"]) {
      await button(admin, tab).click();
      await admin.locator(".record").first().waitFor();
      if (tab === "Sessions")
        await expect(
          admin.getByText(/New game on another device/).first(),
        ).toBeVisible();
      await check(admin);
    }
    await button(admin, "Log out").click();
    await expect(admin.locator("#identifier")).toBeVisible();
    passed(width, "admin");
    // Use an independent browser clock and an isolated backend time offset.
    await other.clock.install();
    await login(other, name, secret);
    await expect(other.locator("h1")).toContainText(name);
    await other.getByText("View profile").click();
    await expect(other.locator("h1")).toContainText("Player profile");
    await other.getByText("← Dashboard").click();
    await expect(other.locator("h1")).toContainText(name);
    await other.evaluate(() => window.dispatchEvent(new Event("pagehide")));
    await expect(other.locator("main")).toBeHidden();
    await other.evaluate(() =>
      window.dispatchEvent(
        new PageTransitionEvent("pageshow", { persisted: true }),
      ),
    );
    await expect(other.locator("h1")).toContainText(name);
    await expect(other.locator("main")).toBeVisible();
    passed(width, "resume");
    offset += 901;
    writeFileSync(process.env.ARENA_TEST_CLOCK, String(offset));
    await other.clock.fastForward(901000);
    await expect(other.locator("#identifier")).toBeVisible();
    await expect(other).toHaveURL(baseURL + "/login");
    await other.goBack();
    await expect(other.locator("#identifier")).toBeVisible();
    await expect(other).toHaveURL(baseURL + "/login");
    await other.reload();
    await expect(other.locator("#identifier")).toBeVisible();
    passed(width, "expiry");
    expect(errors).toEqual([]);
    passed(width, "privacy");
    await Promise.all(pages.map((page) => page.close()));
    console.log(
      width,
      "passed: registration, two sessions, plan, suspension, setup, audit, logout",
    );
  }
} finally {
  await browser.close();
}
