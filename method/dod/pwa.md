# Definition of done: Phone app (PWA)

Read before reporting a phone app finished. The scripted gate is `python3 <brain>/kits/gates/gate.py pwa <project>`.

- [ ] Does `manifest.json` have name, short_name, start_url, display and icons of 192 and 512 px that exist?
- [ ] Does the service worker register?
- [ ] Does the page load with the network off after one visit (Playwright offline check)?
- [ ] Is it installable (manifest linked from the page, icons present, served over HTTPS when deployed)?
- [ ] Is it deployed, and does the report say what to tap on the phone to install it?
