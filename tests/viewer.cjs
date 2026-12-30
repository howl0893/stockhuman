// Run from the repository root with playwright-core and Chrome installed.
const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const { pathToFileURL } = require("node:url");
(async () => {
  const browser = await chromium.launch({
    headless: true,
    channel: "chrome",
    args: [
      "--enable-unsafe-swiftshader",
      "--use-angle=swiftshader-webgl",
      "--enable-webgl",
      "--ignore-gpu-blocklist",
    ],
  });
  try {
    const p = await browser.newPage({ viewport: { width: 1380, height: 875 } });
    p.setDefaultTimeout(12000);
    const errors = [];
    p.on("pageerror", (e) => errors.push(e.message.slice(0, 200)));
    await p.goto(pathToFileURL("Stockhuman.html").href);
    const wait = async (selector, txt) =>
      p.waitForFunction(
        ([sel, t]) => document.querySelector(sel)?.textContent.includes(t),
        [selector, txt],
      );
    const choose = async (n) => p.selectOption("#scenario", String(n - 1));
    await p.waitForSelector("#object option", { state: "attached" });
    assert.equal(await p.locator("#modes button").count(), 2);
    await choose(60);
    await wait("#critical", "b2");
    await p.click("#critical");
    assert.match(await p.locator("#object option:checked").textContent(), /b2/);
    await p.click("#diagnosis summary");
    await p.selectOption("#compare", "60");
    await wait("#diff", "reserve");
    if (process.env.SHOTS) await p.screenshot({ path: "qa/review.png" });
    await p.click("#events button");
    await wait("#time", "1.203");
    await choose(48);
    await p.waitForSelector("#sensorNote:not([hidden])", { state: "attached" });
    await p.selectOption("#signal", { label: "Sensor error · offline" });
    await wait("#reading", "0.03 mm");
    await p.click("#supply summary");
    await wait("#electrical", "Actuator rail");
    assert.equal(await p.inputValue("#compare"), "");
    await choose(63);
    await wait("#events", "stalled");
    await choose(66);
    await wait("#events", "lost tracking");
    await p.selectOption("#signal", { label: "Observation age" });
    await p.click("#events button");
    await wait("#time", "0.427");
    await wait("#metrics", "Drive inhibited");
    await p.click("#outcome button");
    await wait("#time", "0.496");
    await wait("#metrics", "Drive inhibited");
    await choose(55);
    await p.locator("#plies button").last().click();
    await wait("#badge", "Leg fail");
    await wait("#time", "1.278");
    await p.getByText("Experience", { exact: true }).click();
    assert.equal(await p.locator("aside").isVisible(), false);
    await p.getByText("Engineering", { exact: true }).click();
    await p.setViewportSize({ width: 390, height: 844 });
    await p.waitForFunction(() => {
      const strip = document.querySelector("#plies").getBoundingClientRect();
      const button = document
        .querySelector("#plies .current")
        .getBoundingClientRect();
      return button.left >= strip.left - 1 && button.right <= strip.right + 1;
    });
    if (process.env.SHOTS) await p.screenshot({ path: "qa/narrow.png" });
    assert.ok(
      await p.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
    assert.ok(
      await p
        .locator("#plies button")
        .evaluateAll((nodes) =>
          nodes.every((b) => b.scrollWidth <= b.clientWidth),
        ),
    );
    assert.deepEqual(errors, []);
    console.log("Offline Motion Lab checks passed");
  } finally {
    await browser.close();
  }
})();
