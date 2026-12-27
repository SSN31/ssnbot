# SSNBOT

Discord bot (Python, discord.py) that watches your support channels and answers repetitive Rocket League setup questions with the matching FAQ forum post.

## What it does

SSNBOT classifies each message with weighted keyword/regex rules and replies directly to the author with a short answer linking the relevant forum post:

| Category | FAQ post | Example triggers |
| --- | --- | --- |
| Settings, humanisation & ban safety | "How not to get Banned in Rocket League" (`BAN_SETTINGS_THREAD_ID`) | best settings, humanisation, how not to get banned, shaking, whiffs, advanced/premium settings, bot isn't playing well, plays like trash, misses everything |
| RLC not working / errors | "RLC Not Working FIX!" (`FIX_THREAD_ID`) | RLC not working, bot won't open, bot not working, help its not working, keeps giving me errors, dControl, crashing, not injecting, help rlc |
| Controls, resolution & graphics | "ROCKET LEAGUE CONTROLS" (`CONTROLS_THREAD_ID`) | what controls, keybinds, what resolution, graphics/camera/video settings |

If a thread id isn't configured, the reply links the FAQ channel (`FAQ_CHANNEL_ID`) instead.

Safety rules baked in:

- Ignored: bots, webhooks, DMs, and members with Staff / Moderator / Admin / Helper (or configured) roles.
- Per-user cooldown: after SSNBOT replies to a user it ignores that user for 10 minutes, across all categories.
- Channel cooldown: 30 seconds per category per channel, so several people asking the same thing at once only gets one reply.
- Only clear questions / help requests trigger — casual chat and plain statements are left alone (a category needs a score of at least 2, and either question/help wording or a strong phrase match).

## Setup

1. Create an application at the Discord Developer Portal and add a bot.
2. On the Bot page, enable **Message Content Intent**.
3. Invite the bot with View Channels, Send Messages and Read Message History permissions on the channels it should watch.
4. Install and configure:

   ```bash
   cd ssnbot
   pip install -r requirements.txt
   copy .env.example .env   # then fill in DISCORD_TOKEN and the channel/thread IDs
   python bot.py
   ```

Channel and forum post IDs can be copied with Developer Mode enabled (right-click a channel or a forum post -> Copy ID).

## Configuration (`.env`)

| Variable | Default | Meaning |
| --- | --- | --- |
| `DISCORD_TOKEN` | — | Bot token (required) |
| `FAQ_CHANNEL_ID` | — | FAQ forum channel used as fallback link |
| `BAN_SETTINGS_THREAD_ID` | — | "How not to get Banned in Rocket League" post id |
| `FIX_THREAD_ID` | — | "RLC Not Working FIX!" post id |
| `CONTROLS_THREAD_ID` | — | "ROCKET LEAGUE CONTROLS" post id |
| `SUPPORT_CHANNEL_IDS` | empty | Comma-separated channels to monitor; empty = all text channels except the FAQ channel |
| `STAFF_ROLE_IDS` | empty | Role ids never replied to |
| `STAFF_ROLE_NAMES` | `staff,moderator,mod,admin,administrator,helper,owner` | Role names (case-insensitive) never replied to |
| `USER_COOLDOWN_SECONDS` | `600` | Per-user cooldown (10 minutes) |
| `CATEGORY_COOLDOWN_SECONDS` | `30` | Per-channel, per-category cooldown |
| `DRY_RUN` | `false` | When `true`, log decisions instead of replying |

## Testing the routing rules

```bash
cd ssnbot
python router.py "rlc not working" "best camera settings?" "whats up"
python -m unittest discover -s tests
```

Tuning lives in `router.py`: each category is a list of `(regex, weight)` patterns. A category is picked when its score reaches `MIN_SCORE` (2) and the message has a question/help cue or matched a phrase weighted 2+.
