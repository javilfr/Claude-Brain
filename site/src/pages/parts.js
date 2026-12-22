import { FOUR_CHATS } from "../data/measured.js";
import { squares } from "../ui.js";

// Four chats in a row on one statistics project: what each of them ended with.
export function fourChats() {
  const d = FOUR_CHATS;
  const lane = (cls, name, ends) => `<div class="lane ${cls}"><h3>${name}</h3><div class="chats">${ends
    .map((n, i) => `<div><span class="which">Chat ${i + 1}</span>${squares(n, d.of)}<b>${n}</b></div>`).join("")}</div></div>`;
  return `<figure class="four">
  <p>A statistics project with ${d.of} hidden requirements, built over four chats on Opus&nbsp;5.5. After each chat the project’s folder was replaced by a fresh copy. The squares are the requirements met when each chat ended.</p>
  ${lane("plain", "Plain Claude Code", d.plain)}${lane("brain", "With the brain", d.brain)}
  <figcaption>Each chat had pushed its work to a branch of its own, and <code>main</code> held only ${d.fresh} of ${d.of}. The brain’s chats looked for the earlier branch and built on it. The plain chats began again from <code>main</code>. This is one run for each; with a smaller model the same project ended the same way twice more, ${d.plain[3]} and ${d.brain[3]}.</figcaption></figure>`;
}
