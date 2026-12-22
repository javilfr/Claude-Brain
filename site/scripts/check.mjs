// Browser check of the built site: every page has its content at three widths,
// nothing scrolls sideways, every internal link and every old address leads to
// something that exists, and the console stays clean.
import { spawn } from "node:child_process";
import { createRequire } from "node:module";
import { PAGES, MOVED } from "../src/pages/index.js";
// playwright is preinstalled globally in the build container; require() honours NODE_PATH, import does not
const { chromium } = createRequire(import.meta.url)("playwright");

const PORT = 4179;
const BASE = `http://localhost:${PORT}/`;
const srv = spawn("node", ["node_modules/vite/bin/vite.js", "preview", "--port", String(PORT), "--strictPort"], { stdio: ["ignore", "pipe", "inherit"] });
await new Promise((ok, no) => {
  srv.stdout.on("data", (d) => String(d).includes(String(PORT)) && ok());
  srv.on("exit", () => no(new Error(`no server on port ${PORT}`)));
});
const browser = await chromium.launch();
let fail = 0;
const bad = (m) => { fail++; console.log("FAIL", m); };
const links = new Map(); // address -> where it was found
try {
  for (const width of [320, 390, 1280]) {
    const page = await browser.newPage({ viewport: { width, height: 844 } });
    const errors = [];
    page.on("pageerror", (e) => errors.push(String(e)));
    page.on("console", (m) => m.type() === "error" && errors.push(m.text()));
    page.on("request", (r) => !r.url().startsWith(BASE) && !r.url().startsWith("data:") && bad(`request to another site: ${r.url()}`));
    for (const { id } of PAGES) {
      await page.goto(`${BASE}#/${id}`, { waitUntil: "load" });
      await page.evaluate(() => document.fonts.ready);
      const p = await page.evaluate(() => ({
        text: document.querySelector("#app").innerText,
        h1: document.querySelectorAll("h1").length,
        sideways: document.documentElement.scrollWidth - window.innerWidth,
        on: document.querySelector(".nav [aria-current]")?.getAttribute("href") ?? "",
        empty: [...document.querySelectorAll("#app section, #app dd, #app figcaption")].filter((e) => !e.innerText.trim()).length,
        hrefs: [...document.querySelectorAll("a[href]")].map((a) => a.getAttribute("href")),
      }));
      const at = `${width} /${id}`;
      if (p.text.length < 1500) bad(`${at}: only ${p.text.length} characters`);
      if (/undefined|NaN|\[object/.test(p.text)) bad(`${at}: a value is missing in the text`);
      if (p.h1 !== 1) bad(`${at}: ${p.h1} main headings`);
      if (p.empty) bad(`${at}: ${p.empty} empty parts`);
      if (p.sideways > 0) bad(`${at}: scrolls ${p.sideways}px sideways`);
      if (p.on !== (id ? `#/${id}` : "")) bad(`${at}: the menu marks "${p.on}"`);
      p.hrefs.forEach((h) => links.set(h, at));
      console.log(`ok ${at || "home"}: ${p.text.length} characters`);
    }
    if (errors.length) bad(`${width}: console: ${errors.join(" | ")}`);
    await page.close();
  }

  const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
  const lead = async (address, from) => {
    const [, id, anchor] = address.match(/^#\/([a-z]*)(?:#([a-z]+))?$/) || [];
    const known = PAGES.find((p) => p.id === id);
    if (!known) return bad(`${from}: the link ${address} leads nowhere`);
    await page.goto("about:blank");
    await page.goto(BASE + address);
    const got = await page.evaluate((a) => ({ title: document.title, y: a ? document.getElementById(a)?.getBoundingClientRect().top ?? null : 0 }), anchor);
    if (known.title && !got.title.startsWith(known.title)) bad(`${from}: ${address} opens "${got.title}"`);
    if (got.y === null) bad(`${from}: ${address} names a part that does not exist`);
    else if (anchor && Math.abs(got.y) > 60) bad(`${from}: ${address} stops ${Math.round(got.y)}px from its part`);
  };
  for (const [href, from] of links) await lead(href, from);
  for (const [old, now] of Object.entries(MOVED)) {
    await lead(`#/${now}`, `old address ${old}`);
    await page.goto("about:blank");
    await page.goto(`${BASE}#/${old}`);
    const url = page.url();
    if (url !== `${BASE}#/${now}`) bad(`old address ${old}: ends at ${url}`);
  }
  console.log(`ok ${links.size} links and ${Object.keys(MOVED).length} old addresses`);

  // the menu and the way back
  await page.goto(BASE);
  await page.click('.nav a[href="#/evidence"]');
  await page.waitForFunction(() => document.querySelector("h1").innerText.includes("measured"));
  await page.goBack();
  await page.waitForFunction(() => document.querySelector("h1").innerText.includes("leads"));
} finally {
  await browser.close();
  srv.kill();
}
console.log(fail ? `${fail} failures` : "ALL CHECKS PASSED");
process.exit(fail ? 1 : 0);
