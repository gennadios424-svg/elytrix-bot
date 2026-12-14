from __future__ import annotations

import discord
from config import (
    ADMIN_ROLE_IDS, STAFF_ROLE_IDS, MC_HOST, MC_PORT, MC_VERSION,
    STORE_URL, BRAND_BANNER_URL,
)

BLUE = discord.Colour.from_rgb(44, 119, 255)
RAW_ASSETS = "https://raw.githubusercontent.com/gennadios424-svg/elytrix-bot/main/assets"


def branded_embed(title: str, description: str = "", *, colour: discord.Colour = BLUE) -> discord.Embed:
    embed = discord.Embed(title=title, description=description, colour=colour)
    embed.set_footer(text="✦ ELYTRIX SMP  •  JAVA + BEDROCK  •  PLAY YOUR STORY")
    if BRAND_BANNER_URL:
        embed.set_image(url=BRAND_BANNER_URL)
    return embed


def set_art(embed: discord.Embed, name: str) -> discord.Embed:
    # Discord can display the hosted artwork as the large embed image.
    if not BRAND_BANNER_URL:
        embed.set_image(url=f"{RAW_ASSETS}/{name}.svg")
    return embed


def has_any_role(member: discord.Member, role_ids: frozenset[int]) -> bool:
    return member.guild_permissions.administrator or any(r.id in role_ids for r in member.roles)


def staff_check(interaction: discord.Interaction) -> bool:
    return isinstance(interaction.user, discord.Member) and has_any_role(interaction.user, STAFF_ROLE_IDS)


def admin_check(interaction: discord.Interaction) -> bool:
    return isinstance(interaction.user, discord.Member) and has_any_role(interaction.user, ADMIN_ROLE_IDS)


def add_server_fields(embed: discord.Embed) -> None:
    embed.add_field(name="🌐 SERVER ADDRESS", value=f"`{MC_HOST}`", inline=True)
    embed.add_field(name="🔌 PORT", value=f"`{MC_PORT}`", inline=True)
    embed.add_field(name="⚙️ VERSION", value=f"`{MC_VERSION}`", inline=True)
    if STORE_URL:
        embed.add_field(name="🛒 STORE", value=f"[Explore the store]({STORE_URL})", inline=False)
