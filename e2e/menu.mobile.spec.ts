import { test, expect } from "./fixtures";

// Named `*.mobile.spec.ts` so it runs under the mobile-390 / mobile-360
// projects (real phone viewport) and is ignored by the desktop demo project.
//
// The sidebar is hidden on phones, so Nutrition is only reachable through the
// bottom bar's "More" menu. This proves that path end to end and that the
// nutrition page's medical disclaimer shows up.
test.describe("Mobile menu reaches Nutrition", () => {
  test("open the menu, go to Nutrition, see the medical disclaimer", async ({ page }) => {
    await page.goto("/dashboard");
    await page.waitForLoadState("load");

    // Open the full-screen menu (it lists every section, including Nutrition).
    await page.getByTestId("mobile-more-button").click();

    const menu = page.getByRole("dialog");
    await expect(menu).toBeVisible();

    // Follow the Nutrition link inside the menu (href is locale-independent).
    await menu.locator('a[href="/nutrition"]').click();

    await expect(page).toHaveURL(/\/nutrition$/);
    await expect(page.getByTestId("medical-disclaimer")).toBeVisible();
    // The menu closed on navigation.
    await expect(page.getByRole("dialog")).toHaveCount(0);
  });
});
