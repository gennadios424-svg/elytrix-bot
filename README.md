# ELYTRIX Bot

<p align="center">
  <img src="assets/elytrix-banner.svg" alt="ELYTRIX SMP banner" width="100%">
</p>

A clean, persistent Discord companion for ELYTRIX SMP, built with Python and discord.py.

## Features
- Consistent blue ELYTRIX embeds, custom banner artwork source, thumbnails and branded footers.
- `/keyall`: role-restricted countdown announcement in the channel where it is invoked, with a Discord live timestamp and optional bonus copy.
- `/giveaway`: persistent button-entry giveaways backed by SQLite; entries and active giveaways survive bot restarts.
- `/welcome setup`: choose the welcome channel; automatic member welcome embeds are sent there.
- `/welcome test`: privately preview the welcome design.
- `/serverinfo`: Minecraft Java status lookup and persistent admin toggle.
- Centralized role checks, structured logging, and private configuration.

## Setup
1. Install Python 3.10 or newer.
2. Copy `.env.example` to a new file named `.env`.
3. Put your Discord bot token in `.env`. Never commit or share that file.
4. In the Discord Developer Portal, enable the **Server Members Intent** for the bot.
5. Install dependencies: `py -m pip install -r requirements.txt`.
6. Start the bot: `py bot.py`.

The bot needs View Channels, Send Messages, Embed Links, Read Message History, and Use Application Commands. It needs permission to mention @everyone in channels where staff use `/keyall`.

## Commands

| Command | Access | Purpose |
|---|---|---|
| `/keyall duration unit bonus` | Configured staff roles | Publishes a countdown in the current channel |
| `/giveaway prize duration_minutes winners` | Configured staff roles | Starts a persistent giveaway in the current channel |
| `/welcome setup channel` | Owner/admin roles | Sets the welcome channel |
| `/welcome test` | Owner/admin roles | Privately previews the welcome embed |
| `/serverinfo` | Everyone | Shows server details and live Java status |
| `/serverinfo_toggle enabled` | Owner/admin roles | Enables or disables server info |

Staff and admin role IDs are configured in `.env.example`. Edit them if your server roles change. Slash commands are synced directly to the configured ELYTRIX guild.

## Security
- Keep `.env`, the SQLite database, and logs private.
- If a token has ever been uploaded or shared, reset it in the Discord Developer Portal.
- The repository intentionally contains no bot token.
- SQLite data is stored in `elytrix.sqlite3` in the working directory.

## Notes
- Tickets and application workflows are intentionally not loaded yet.
- Set `BRAND_BANNER_URL` to a publicly accessible PNG or JPG if you want the banner shown inside Discord embeds.
- `STORE_URL` is optional and appears only when configured.
- Automated checks run on pushes and pull requests.
