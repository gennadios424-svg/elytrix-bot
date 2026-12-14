# ELYTRIX Bot
A polished Discord companion for ELYTRIX SMP.

## Features
- Branded welcome, giveaway, donation and update embeds.
- `/keyall` countdown; `/giveaway` persistent button giveaway.
- `/welcome setup` and `/welcome test`.
- `/donate show` displays the €50 goal; `/donate add amount member` records received contributions and updates the bar.
- `/updates info significant` publishes regular or major announcements. Major updates ping @everyone.
- `/mediainfo` shows private TikTok targets: 1,000 views, 125 followers, 5–10 average live viewers.
- `/serverinfo` and `/mediainfo` are owner/admin-only.
- `/rules` and `/help` are public.

## Access
| Commands | Access |
|---|---|
| `/help`, `/rules`, `/donate show`, `/giveaway` | Everyone (giveaway creation is staff-only) |
| `/keyall`, `/updates`, `/donate add` | Staff |
| `/welcome setup`, `/welcome test`, `/serverinfo`, `/serverinfo_toggle`, `/mediainfo` | Owner/admin |

## Donation tracking
The goal starts at €50. Example: `/donate add amount:5 member:Steve`. The bot only records donations entered by staff; it does not process payments. Only record confirmed contributions.

## Setup
1. Use Python 3.10+ (Python 3.12 recommended for hosting).
2. Copy `.env.example` to `.env` and add your Discord bot token.
3. Enable **Server Members Intent** in the Discord Developer Portal.
4. Install: `py -m pip install -r requirements.txt`.
5. Start: `py bot.py`.

Required permissions: View Channels, Send Messages, Embed Links, Read Message History and Use Application Commands. Allow @everyone mentions only in channels where staff use keyall/major updates.

Keep `.env`, the SQLite database and logs private. Reset any token ever shared or uploaded.
