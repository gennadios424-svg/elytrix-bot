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

    @app_commands.command(name="serverinfo", description="Staff-only live Minecraft server information.")
    @app_commands.guild_only()
    async def serverinfo(self, interaction: discord.Interaction):
        if not admin_check(interaction):
            return await interaction.response.send_message("This information is reserved for the owner/admin team.", ephemeral=True)
        enabled = await get_setting(interaction.guild_id, "serverinfo_enabled", 1)
        if not enabled:
            return await interaction.response.send_message("Server information is currently disabled.", ephemeral=True)
        await interaction.response.defer(ephemeral=True)
        embed = branded_embed("🌐  ELYTRIX SMP · OPERATIONS", "Private server information for the management team.")
        embed.add_field(name="SERVER ADDRESS", value=f"`{MC_HOST}`", inline=True)
        embed.add_field(name="PORT", value=f"`{MC_PORT}`", inline=True)
        embed.add_field(name="VERSION", value=f"`{MC_VERSION}`", inline=True)
        try:
            status = await JavaServer.lookup(f"{MC_HOST}:{MC_PORT}").async_status()
            embed.add_field(name="LIVE JAVA STATUS", value=f"🟢 Online\n**Players:** {status.players.online}/{status.players.max}", inline=False)
        except Exception:
            embed.add_field(name="LIVE JAVA STATUS", value="⚪ Status unavailable. Try again later.", inline=False)
        await interaction.followup.send(embed=embed, ephemeral=True)

    @app_commands.command(name="serverinfo_toggle", description="Enable or disable staff server information.")
    @app_commands.guild_only()
    async def serverinfo_toggle(self, interaction: discord.Interaction, enabled: bool):
        if not admin_check(interaction):
            return await interaction.response.send_message("Only the owner/admin team can change this setting.", ephemeral=True)
        await set_setting(interaction.guild_id, "serverinfo_enabled", int(enabled))
        await interaction.response.send_message(f"Staff server information is now **{'enabled' if enabled else 'disabled'}**.", ephemeral=True)


async def setup(bot: commands.Bot):
    await bot.add_cog(ServerInfo(bot))
