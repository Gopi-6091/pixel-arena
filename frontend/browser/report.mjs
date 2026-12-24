import { chromium, firefox, webkit, expect } from "@playwright/test";

for (const engine of [chromium, webkit, firefox]) {
  const browser = await engine.launch();
  try {
    for (const width of [375, 1280]) {
      const page = await browser.newPage({ viewport: { width, height: 800 } });
      await page.goto(new URL("../report.html", import.meta.url).href);
      const rows = page.locator("tbody tr");
      await expect(rows).toHaveCount(80);
      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      ).toBe(true);
      await page.selectOption("#group", "WebKit");
      await page.selectOption("#width", "375");
      await expect(rows).toHaveCount(11);
      await page.fill("input", "automatic expiry");
      await expect(rows).toHaveCount(1);
      await page.selectOption("#status", "Fail");
      await expect(rows).toHaveCount(0);
      await page.getByRole("button", { name: "Clear" }).click();
      await expect(rows).toHaveCount(80);
      console.log(engine.name(), width, "report verified");
      await page.close();
    }
  } finally {
    await browser.close();
  }
}
