import "@fontsource-variable/archivo/wdth.css";
import "./style.css";
import { PAGES, MOVED } from "./pages/index.js";

const app = document.getElementById("app");
const nav = document.getElementById("nav");
const HOME_TITLE = document.title;

nav.innerHTML = PAGES.filter((p) => p.nav).map((p) => `<a href="#/${p.id}">${p.nav}</a>`).join("");

let shown = null;
function route(first) {
  let [id, anchor] = location.hash.replace(/^#\/?/, "").split("#");
  if (id in MOVED) {
    history.replaceState(null, "", `#/${MOVED[id]}`);
    [id, anchor] = MOVED[id].split("#");
  }
  const page = PAGES.find((p) => p.id === id) || PAGES[0];
  if (page !== shown) {
    shown = page;
    app.innerHTML = page.render();
    document.title = page.title ? `${page.title} – The Brain` : HOME_TITLE;
    nav.querySelectorAll("a").forEach((a) => {
      if (a.getAttribute("href") === `#/${page.id}`) a.setAttribute("aria-current", "page");
      else a.removeAttribute("aria-current");
    });
    document.body.dataset.page = page.id || "home";
    if (first !== true) app.focus({ preventScroll: true });
  }
  const at = anchor && document.getElementById(anchor);
  if (at) at.scrollIntoView({ block: "start" });
  else window.scrollTo(0, 0);
}
addEventListener("hashchange", route);
route(true);
