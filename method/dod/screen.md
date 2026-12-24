# Definition of done: Screen

Read before reporting a user interface screen done. `node <brain>/kits/look/proof.js <page or folder> --wide --steps <file>` takes the pictures and lists the faults a machine can prove; the look itself is judged by opening them (`kits/look/README.md`).

- [ ] Were screenshots captured at phone and desktop widths, light and dark, for every state the spec lists (empty, loading, error, long text)?
- [ ] Does nothing read as unfinished: no "yet", "unknown" or "0 photos", no empty part, no button nobody will use, and is every example marked as one? (Where he fills it in himself, an empty state is right.)
- [ ] Are the screenshots newer than the last edit to the screen, and were they looked at?
- [ ] Does it use the design tokens, with no hard-coded colours or spacing?
- [ ] Does it pass an automated accessibility audit, with body text contrast of at least 4.5:1 and touch targets of at least 44 points?
- [ ] Do long text, large text and other UI languages fit without breaking the layout?
- [ ] Does motion respect reduce-motion, with no layout shift on load?
- [ ] Is it none of the habits `node <brain>/kits/look/lot.js` prints (what this model designs every time, and what gives its hand away)?
- [ ] Are screenshots stored outside git history unless the project chose otherwise?
