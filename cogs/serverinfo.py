from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands
from mcstatus import JavaServer

from config import MC_HOST, MC_PORT, MC_VERSION
from storage import get_setting, set_setting
from cogs.common import branded_embed, admin_check


class ServerInfo(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(
        name="serverinfo", description="Show ELYTRIX SMP details and live Java status."
    )
    @app_commands.guild_only()
    async def serverinfo(self, interaction: discord.Interaction):
        enabled = await get_setting(interaction.guild_id, "serverinfo_enabled", 1)
        if not enabled:
            return await interaction.response.send_message(
                "Server information commands are currently disabled.",
                ephemeral=True,
            )

        await interaction.response.defer()
        embed = branded_embed(
            "🌐  ELYTRIX SMP", "Your next adventure starts here."
        )
        embed.add_field(name="IP", value=f"`{MC_HOST}`", inline=True)
        embed.add_field(name="PORT", value=f"`{MC_PORT}`", inline=True)
        embed.add_field(name="VERSION", value=f"`{MC_VERSION}`", inline=True)

        try:
            server = JavaServer.lookup(f"{MC_HOST}:{MC_PORT}")
            status = await server.async_status()
            embed.add_field(
                name="LIVE JAVA STATUS",
                value=(
                    f"🟢 Online\n"
                    f"**Players:** {status.players.online}/{status.players.max}"
                ),
                inline=False,
            )
        except Exception:
            embed.add_field(
                name="LIVE JAVA STATUS",
                value="⚪ Status unavailable right now. Please try again later.",
                inline=False,
            )

        await interaction.followup.send(embed=embed)

    @app_commands.command(
        name="serverinfo_toggle",
        description="Enable or disable the public /serverinfo command.",
    )
    @app_commands.guild_only()
    @app_commands.describe(enabled="Whether /serverinfo should be available")
    async def serverinfo_toggle(
        self, interaction: discord.Interaction, enabled: bool
    ):
        if not admin_check(interaction):
            return await interaction.response.send_message(
                "Only owner/admin roles can change this setting.",
                ephemeral=True,
            )

        await set_setting(
            interaction.guild_id, "serverinfo_enabled", int(enabled)
        )
        state = "enabled" if enabled else "disabled"
        await interaction.response.send_message(
            f"/serverinfo is now **{state}**.", ephemeral=True
        )


async def setup(bot: commands.Bot):
    await bot.add_cog(ServerInfo(bot))
