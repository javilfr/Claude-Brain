import "./style.css";
import { PAGES } from "./pages/index.js";

const app = document.getElementById("app");
const nav = document.getElementById("nav");
const menuBtn = document.querySelector(".menu-btn");

nav.innerHTML = PAGES.filter((p) => p.nav).map((p) => `<a href="#/${p.id}" data-id="${p.id}">${p.nav}</a>`).join("");
document.getElementById("foot").innerHTML = `
  <p>The Brain, version 0.11.0. Every number on this site comes from the brain's own result files: trial rows in <code>evals/runs/</code>,
  the programme reports in <code>docs/plan/</code>, and the decision log <code>docs/DECISIONS.md</code>.</p>
  <p>Where a result rests on one trial, a single model or a tiny sample, the page says so.</p>`;

menuBtn.addEventListener("click", () => {
  const open = nav.classList.toggle("open");
  menuBtn.setAttribute("aria-expanded", open);
});

function route() {
  const hash = location.hash.replace(/^#\/?/, "");
  const [id] = hash.split("#");
  const page = PAGES.find((p) => p.id === id) || PAGES[0];
  app.innerHTML = `<div class="page-in">${page.render()}</div>`;
  document.title = page.title ? `${page.title} · The Brain` : "The Brain: a measured operating system for Claude Code";
  nav.querySelectorAll("a").forEach((a) => a.classList.toggle("on", a.dataset.id === page.id));
  nav.classList.remove("open");
  menuBtn.setAttribute("aria-expanded", "false");
  window.scrollTo({ top: 0, behavior: "instant" });
  page.mount?.(app);
  wire();
}

function wire() {
  // in-page anchors: hash routing owns location.hash, so scroll by hand
  app.querySelectorAll("a[data-anchor]").forEach((a) =>
    a.addEventListener("click", (e) => {
      e.preventDefault();
      document.getElementById(a.getAttribute("href").slice(1))?.scrollIntoView({ behavior: "smooth", block: "start" });
    })
  );
  const io = new IntersectionObserver(
    (entries) =>
      entries.forEach((en) => {
        if (!en.isIntersecting) return;
        const el = en.target;
        el.classList.add("in");
        el.querySelectorAll(".bar-fill[data-w]").forEach((b, i) => setTimeout(() => (b.style.width = b.dataset.w + "%"), 60 * i));
        el.querySelectorAll(".fg[data-pct]").forEach((c) => (c.style.strokeDashoffset = 351.86 * (1 - c.dataset.pct / 100)));
        el.querySelectorAll("[data-count]").forEach(countUp);
        if (el.matches("[data-count]")) countUp(el);
        io.unobserve(el);
      }),
    { threshold: 0, rootMargin: "0px 0px -6% 0px" }
  );
  app.querySelectorAll(".rv, .ticker").forEach((el) => io.observe(el));
}

function countUp(el) {
  if (el.dataset.done) return;
  el.dataset.done = 1;
  const target = parseFloat(el.dataset.count);
  const text = el.textContent;
  const dec = (text.match(/\.(\d+)/) || [, ""])[1].length;
  const pre = text.match(/^[^\d]*/)[0];
  const post = text.match(/[^\d.]*$/)[0];
  const t0 = performance.now();
  const step = (t) => {
    const k = Math.min(1, (t - t0) / 1400);
    const e = 1 - Math.pow(1 - k, 3);
    el.textContent = pre + (target * e).toFixed(dec) + post;
    if (k < 1) requestAnimationFrame(step);
    else el.textContent = text;
  };
  requestAnimationFrame(step);
}

// background: a slow neural field
function field() {
  const c = document.getElementById("field");
  const x = c.getContext("2d");
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  let w, h, pts;
  const dpr = Math.min(2, devicePixelRatio || 1);
  const resize = () => {
    w = c.width = innerWidth * dpr;
    h = c.height = innerHeight * dpr;
    const n = Math.round(Math.min(90, (innerWidth * innerHeight) / 16000));
    pts = Array.from({ length: n }, () => ({ x: Math.random() * w, y: Math.random() * h, vx: (Math.random() - 0.5) * 0.25 * dpr, vy: (Math.random() - 0.5) * 0.25 * dpr, p: Math.random() * 6.28 }));
  };
  resize();
  addEventListener("resize", resize);
  const D = 150 * dpr;
  const tick = () => {
    x.clearRect(0, 0, w, h);
    for (const p of pts) {
      p.x += p.vx; p.y += p.vy; p.p += 0.02;
      if (p.x < 0 || p.x > w) p.vx *= -1;
      if (p.y < 0 || p.y > h) p.vy *= -1;
    }
    for (let i = 0; i < pts.length; i++)
      for (let j = i + 1; j < pts.length; j++) {
        const a = pts[i], b = pts[j];
        const d = Math.hypot(a.x - b.x, a.y - b.y);
        if (d < D) {
          x.strokeStyle = `rgba(${i % 2 ? "139,92,246" : "34,211,238"},${0.22 * (1 - d / D)})`;
          x.lineWidth = dpr;
          x.beginPath(); x.moveTo(a.x, a.y); x.lineTo(b.x, b.y); x.stroke();
        }
      }
    for (const p of pts) {
      x.fillStyle = `rgba(200,190,255,${0.35 + 0.3 * Math.sin(p.p)})`;
      x.beginPath(); x.arc(p.x, p.y, 1.6 * dpr, 0, 6.28); x.fill();
    }
    requestAnimationFrame(tick);
  };
  tick();
}

addEventListener("hashchange", route);
route();
field();
