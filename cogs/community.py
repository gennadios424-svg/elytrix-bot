from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from config import WELCOME_CHANNEL_ID
from storage import get_setting, set_setting
from cogs.common import branded_embed, add_server_fields, admin_check


class Community(commands.Cog):
    welcome = app_commands.Group(
        name="welcome",
        description="Configure and preview ELYTRIX welcome messages.",
    )

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @welcome.command(
        name="setup",
        description="Choose the channel for automatic welcome messages.",
    )
    @app_commands.guild_only()
    @app_commands.describe(channel="Channel where new members should be welcomed")
    async def welcome_setup(
        self, interaction: discord.Interaction, channel: discord.TextChannel
    ):
        if not admin_check(interaction):
            return await interaction.response.send_message(
                "Only owner/admin roles can configure welcome messages.",
                ephemeral=True,
            )

        bot_member = interaction.guild.me
        permissions = channel.permissions_for(bot_member)
        if not permissions.send_messages or not permissions.embed_links:
            return await interaction.response.send_message(
                "I need **Send Messages** and **Embed Links** in that channel.",
                ephemeral=True,
            )

        await set_setting(interaction.guild_id, "welcome_channel_id", channel.id)
        await interaction.response.send_message(
            f"Welcome messages will now be sent in {channel.mention}.",
            ephemeral=True,
        )

    @welcome.command(
        name="test",
        description="Preview the ELYTRIX welcome embed privately.",
    )
    @app_commands.guild_only()
    async def welcome_test(self, interaction: discord.Interaction):
        if not admin_check(interaction):
            return await interaction.response.send_message(
                "Only owner/admin roles can preview welcome messages.",
                ephemeral=True,
            )

        embed = self.build_welcome_embed(
            interaction.user, interaction.guild.member_count
        )
        await interaction.response.send_message(
            "Welcome message preview:", embed=embed, ephemeral=True
        )

    @staticmethod
    def build_welcome_embed(member: discord.abc.User, member_count: int | None):
        embed = branded_embed(
            f"Welcome to ELYTRIX, {member.display_name}!",
            f"Hey {member.mention}, welcome to the community.\n\n"
            "Explore, meet the players, and get ready for your next adventure.\n"
            "**Server:** `elytrixsmp.nl`",
        )
        embed.set_thumbnail(url=member.display_avatar.url)
        embed.add_field(
            name="MEMBER",
            value=f"#{member_count or '—'}",
            inline=True,
        )
        embed.add_field(
            name="JAVA + BEDROCK",
            value="Players on both editions are welcome.",
            inline=True,
        )
        add_server_fields(embed)
        return embed

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        channel_id = await get_setting(
            member.guild.id, "welcome_channel_id", WELCOME_CHANNEL_ID
        )
        channel = member.guild.get_channel(channel_id) if channel_id else None
        if not isinstance(channel, discord.TextChannel):
            return

        embed = self.build_welcome_embed(member, member.guild.member_count)
        try:
            await channel.send(
                embed=embed,
                allowed_mentions=discord.AllowedMentions(
                    users=True, roles=False, everyone=False
                ),
            )
        except discord.Forbidden:
            return


async def setup(bot: commands.Bot):
    await bot.add_cog(Community(bot))
