// Browser check: build output served by vite preview; every page renders, has content,
// no console errors, no sideways scroll at phone width, charts animate in, mode picker works.
import { spawn } from "node:child_process";
import { createRequire } from "node:module";
// playwright is preinstalled globally in the build container; require() honours NODE_PATH, import does not
const { chromium } = createRequire(import.meta.url)("playwright");

const PORT = 4179;
const ROUTES = ["", "how", "engine", "memory", "helpers", "evidence", "quality", "study", "research", "decisions", "limits", "process"];
const srv = spawn("node", ["node_modules/vite/bin/vite.js", "preview", "--port", String(PORT), "--strictPort"], { stdio: "pipe" });
await new Promise((r) => srv.stdout.on("data", (d) => String(d).includes(String(PORT)) && r()));
const browser = await chromium.launch();
let fail = 0;
const bad = (m) => { fail++; console.log("FAIL", m); };
try {
  for (const width of [390, 1280]) {
    const page = await browser.newPage({ viewport: { width, height: 844 } });
    const errors = [];
    page.on("pageerror", (e) => errors.push(String(e)));
    page.on("console", (m) => m.type() === "error" && !/fonts\.(googleapis|gstatic)/.test(m.text()) && errors.push(m.text()));
    for (const r of ROUTES) {
      await page.goto(`http://localhost:${PORT}/#/${r}`, { waitUntil: "load" });
      await page.waitForTimeout(250);
      const info = await page.evaluate(() => ({
        text: document.querySelector("#app").innerText.length,
        h1: document.querySelector("#app h1")?.innerText || "",
        sideways: document.documentElement.scrollWidth - window.innerWidth,
        sections: document.querySelectorAll("#app section").length,
        navOn: document.querySelector(".nav a.on")?.dataset.id ?? null,
      }));
      if (info.text < 1500) bad(`${width} /${r}: only ${info.text} chars`);
      if (!info.h1) bad(`${width} /${r}: no h1`);
      if (info.sideways > 1) bad(`${width} /${r}: sideways scroll ${info.sideways}px`);
      if (info.navOn !== r) bad(`${width} /${r}: nav highlight ${info.navOn}`);
      // scroll through so reveals and bars fire
      await page.evaluate(async () => { for (let y = 0; y <= document.body.scrollHeight; y += 400) { window.scrollTo({ top: y, behavior: "instant" }); await new Promise((s) => setTimeout(s, 70)); } });
      await page.waitForTimeout(500);
      const hidden = await page.evaluate(() => [...document.querySelectorAll(".rv")].filter((e) => !e.classList.contains("in")).length);
      const flat = await page.evaluate(() => [...document.querySelectorAll(".bar-fill")].filter((b) => !b.style.width).length);
      if (hidden) bad(`${width} /${r}: ${hidden} blocks never revealed`);
      if (flat) bad(`${width} /${r}: ${flat} bars never filled`);
      console.log(`ok ${width}px /${r || "home"}: ${info.sections} sections, ${info.text} chars`);
    }
    // interaction: the mode picker changes the detail card
    await page.goto(`http://localhost:${PORT}/#/how`);
    await page.click('.mode[data-i="3"]');
    const det = await page.textContent("#mode-detail");
    if (!det.includes("project")) bad(`${width}: mode picker did not switch`);
    // the container replay ends at the measured counts
    await page.goto(`http://localhost:${PORT}/#/`);
    await page.evaluate(() => document.getElementById("sim").scrollIntoView({ block: "center", behavior: "instant" }));
    await page.waitForFunction(() => document.getElementById("sim-no").textContent === "After four chats", null, { timeout: 30000 }).catch(() => bad(`${width}: replay did not finish`));
    const counts = await page.$$eval(".lane-n span", (s) => s.map((x) => x.textContent));
    if (counts.join() !== "5,15") bad(`${width}: replay ended at ${counts}`);
    // the plain switch turns every stylesheet off and back on
    await page.click('.view button[data-view="plain"]');
    const off = await page.evaluate(() => [...document.styleSheets].every((s) => s.disabled));
    await page.click('.view button[data-view="brain"]');
    const on = await page.evaluate(() => [...document.styleSheets].some((s) => !s.disabled));
    if (!off || !on) bad(`${width}: plain switch failed (off ${off}, on ${on})`);
    if (width === 390) {
      await page.goto(`http://localhost:${PORT}/#/`);
      await page.click(".menu-btn");
      await page.click('.nav a[data-id="evidence"]');
      await page.waitForTimeout(200);
      if (!(await page.textContent("#app h1")).includes("plain")) bad("phone menu navigation failed");
    }
    if (errors.length) bad(`${width}: console errors: ${errors.join(" | ")}`);
    await page.close();
  }
  const shot = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  for (const r of ["", "evidence", "process"]) {
    await shot.goto(`http://localhost:${PORT}/#/${r}`);
    await shot.waitForTimeout(900);
    await shot.screenshot({ path: `${process.env.SHOT_DIR || "/tmp"}/site-${r || "home"}.png` });
  }
} finally {
  await browser.close();
  srv.kill();
}
console.log(fail ? `${fail} failures` : "ALL CHECKS PASSED");
process.exit(fail ? 1 : 0);
