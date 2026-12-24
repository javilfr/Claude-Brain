# Add an API key

**Why:** secrets never go in chat or files.

**Clicks, a key a chat needs:** get it from `<service>` > API keys > Create; when the secure form appears in the chat, paste it there and Save (or claude.ai > environment settings > network secrets > Add, host `<api host>`).

**Clicks, a key the finished app needs:** vercel.com > the project > Settings > Environment Variables > name `<NAME>`, paste the key, Save. Then Deployments > the newest > Redeploy, because a deployment that exists keeps the old value.

**Before the second kind:** only code on the server may read the key. A variable that is built into the page (names starting with `NEXT_PUBLIC_` or `VITE_`) can be read by every visitor.

**Check:** I make one request to `<api host>`, or use the part of the live app that needs the key, and report the status (200, not 401).
