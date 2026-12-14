"""Small async SQLite layer; settings, giveaways and donations survive restarts."""
from __future__ import annotations

import aiosqlite

DB_PATH = "elytrix.sqlite3"


async def initialize() -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.executescript("""
        PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS guild_settings (
            guild_id INTEGER PRIMARY KEY,
            welcome_channel_id INTEGER,
            serverinfo_enabled INTEGER NOT NULL DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS giveaways (
            message_id INTEGER PRIMARY KEY,
            guild_id INTEGER NOT NULL,
            channel_id INTEGER NOT NULL,
            host_id INTEGER NOT NULL,
            prize TEXT NOT NULL,
            winners INTEGER NOT NULL,
            ends_at INTEGER NOT NULL,
            ended INTEGER NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS giveaway_entries (
            message_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            PRIMARY KEY (message_id, user_id)
        );
        CREATE TABLE IF NOT EXISTS donations (
            guild_id INTEGER NOT NULL,
            user_label TEXT NOT NULL,
            amount_cents INTEGER NOT NULL,
            created_at INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS donation_totals (
            guild_id INTEGER PRIMARY KEY,
            total_cents INTEGER NOT NULL DEFAULT 0
        );
        """)
        await db.commit()


async def get_setting(guild_id: int, key: str, default=None):
    allowed = {"welcome_channel_id", "serverinfo_enabled"}
    if key not in allowed:
        raise ValueError("Unsupported setting")
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            f"SELECT {key} FROM guild_settings WHERE guild_id = ?", (guild_id,)
        ) as cursor:
            row = await cursor.fetchone()
    return row[0] if row and row[0] is not None else default


async def set_setting(guild_id: int, key: str, value) -> None:
    allowed = {"welcome_channel_id", "serverinfo_enabled"}
    if key not in allowed:
        raise ValueError("Unsupported setting")
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            f"""INSERT INTO guild_settings (guild_id, {key}) VALUES (?, ?)
            ON CONFLICT(guild_id) DO UPDATE SET {key}=excluded.{key}""",
            (guild_id, value),
        )
        await db.commit()
