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
    await p.click("#sOpen");
    await wait("#sStats", "Run fit RMS");
    await p.selectOption("#sDesign", "2");
    await p.selectOption("#sPair", "1");
    await wait("#sPeer", "Hall 25");
    await p.locator("#sTime").fill("110");
    await wait("#sNow", "0.440");
    await p.selectOption("#sLayer", "7");
    await p.selectOption("#sRange", "0.2");
    await p.selectOption("#sGain", "10");
    if (process.env.SHOTS) await p.screenshot({ path: "qa/sensor.png" });
    await p.selectOption("#sLayer", "10");
    await wait("#sProbe", "Corrected");
    await wait("#sNow", "0.440");
    await p.click("#sStep");
    await wait("#sNow", "0.444");
    await p.selectOption("#sStudy", "6");
    await wait("#sKind", "Closed loop");
    await p
      .locator("#sActions button")
      .filter({ hasText: "Tracking lost" })
      .click();
    await wait("#sStatus", "Drive inhibited");
    await p
      .locator("#sActions button")
      .filter({ hasText: "Data resumed" })
      .click();
    await wait("#sStatus", "Drive inhibited");
    await wait("#sStatus", "data resumed");
    await p.selectOption("#sStudy", "12");
    await wait("#sProbe", "Probe / scan end");
    await p
      .locator("#sActions button")
      .filter({ hasText: "Tracking lost" })
      .click();
    await wait("#sStatus", "Drive inhibited");
    await wait("#sNow", "0.548");
    await p.selectOption("#sStudy", "14");
    await wait("#sSetup", "Estimated gain and height");
    await wait("#sKind", "Closed loop · pass");
    await wait("#sNow", "0.548");
    await p.selectOption("#sStudy", "9");
    await wait("#sActions", "Weak field");
    await p.click("#sClose");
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
    await p.click("#sOpen");
    await p.click("#sStep");
    await wait("#sNow", "0.004");
    if (process.env.SHOTS) await p.screenshot({ path: "qa/smobile.png" });
    assert.ok(
      await p
        .locator("#senseLab")
        .evaluate((n) => n.scrollWidth <= n.clientWidth),
    );
    await p.keyboard.press("Escape");
    assert.deepEqual(errors, []);
    console.log("Offline Motion Lab checks passed");
  } finally {
    await browser.close();
  }
})();
