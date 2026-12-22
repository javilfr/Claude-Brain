import home from "./home.js";
import how from "./how.js";
import evidence from "./evidence.js";
import quality from "./quality.js";

export const PAGES = [home, how, evidence, quality];

// Addresses of pages that were folded into these four, so that old links still arrive.
export const MOVED = {
  engine: "how", memory: "how#learn", helpers: "how#models", decisions: "how", process: "",
  study: "evidence#short", research: "evidence#research", limits: "evidence#sure",
};
