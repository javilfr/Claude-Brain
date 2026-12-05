# Add an API key (secure credential form)

**Why:** secrets never go in chat or files.

**Clicks:** get the key from `<service>` > API keys > Create; when the secure form appears in the chat, paste it there and Save (or claude.ai > environment settings > network secrets > Add, host `<api host>`).

**Check:** I make one request to `<api host>` and report the status (200, not 401).
