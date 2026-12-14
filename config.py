"""Environment-backed configuration for ELYTRIX Bot."""
from __future__ import annotations

import os
from dotenv import load_dotenv

load_dotenv()


def _int(name: str, default: int = 0) -> int:
    raw = os.getenv(name, str(default)).strip()
    try:
        return int(raw) if raw else default
    except ValueError:
        return default


def _ids(name: str, default: str = "") -> frozenset[int]:
    values = os.getenv(name, default).split(",")
    parsed: set[int] = set()
    for value in values:
        value = value.strip()
        if value.isdigit():
            parsed.add(int(value))
    return frozenset(parsed)


TOKEN = os.getenv("DISCORD_TOKEN", "").strip()
GUILD_ID = _int("GUILD_ID", 1567947414407741440)
MC_HOST = os.getenv("MC_HOST", "elytrixsmp.nl").strip()
MC_PORT = _int("MC_PORT", 1160)
MC_VERSION = os.getenv("MC_VERSION", "1.21.11").strip()
STORE_URL = os.getenv("STORE_URL", "").strip()
BRAND_BANNER_URL = os.getenv("BRAND_BANNER_URL", "").strip()

WELCOME_CHANNEL_ID = _int("WELCOME_CHANNEL_ID", 1582099620006465657)
ANNOUNCEMENTS_CHANNEL_ID = _int("ANNOUNCEMENTS_CHANNEL_ID", 1582033894016815265)
GIVEAWAYS_CHANNEL_ID = _int("GIVEAWAYS_CHANNEL_ID", 1582033901608505445)
APPLICATION_CHANNEL_ID = _int("APPLICATION_CHANNEL_ID", 1582033919606399059)

STAFF_ROLE_IDS = _ids(
    "STAFF_ROLE_IDS",
    "1582033810474795233,1582033819144421457,1582033827444949225,"
    "1582033825205194833,1582033817865162904,1582033814560051293,1582033814408925185",
)
ADMIN_ROLE_IDS = _ids("ADMIN_ROLE_IDS", "1582033810474795233,1582033819144421457")
