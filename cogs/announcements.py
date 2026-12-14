from __future__ import annotations

import logging
import random
import time

import aiosqlite
import discord
from discord import app_commands
from discord.ext import commands, tasks

from storage import DB_PATH
from cogs.common import branded_embed, add_server_fields, staff_check

log = logging.getLogger("elytrix.giveaways")


class GiveawayView(discord.ui.View):
    """Persistent entry button; the same custom ID works after bot restarts."""

    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Enter giveaway",
        emoji="🎉",
        style=discord.ButtonStyle.primary,
        custom_id="elytrix:giveaway:enter",
    )
    async def enter(self, interaction: discord.Interaction, button: discord.ui.Button):
        async with aiosqlite.connect(DB_PATH) as db:
            async with db.execute(
                "SELECT ended FROM giveaways WHERE message_id = ?",
                (interaction.message.id,),
            ) as cursor:
                row = await cursor.fetchone()

            if not row or row[0]:
                return await interaction.response.send_message(
                    "This giveaway has ended.", ephemeral=True
                )

            try:
                await db.execute(
                    "INSERT INTO giveaway_entries (message_id, user_id) VALUES (?, ?)",
                    (interaction.message.id, interaction.user.id),
                )
                await db.commit()
            except aiosqlite.IntegrityError:
                return await interaction.response.send_message(
                    "You're already entered. Good luck!", ephemeral=True
                )

        await interaction.response.send_message("You're in! Good luck.", ephemeral=True)


class Announcements(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.finish_giveaways.start()

    def cog_unload(self):
        self.finish_giveaways.cancel()

    @app_commands.command(
        name="keyall",
        description="Publish a branded keyall countdown in the channel you're using.",
    )
    @app_commands.guild_only()
    @app_commands.describe(
        duration="Countdown length",
        unit="Choose minutes or hours",
        bonus="Optional extra message shown in the announcement",
    )
    @app_commands.choices(
        unit=[
            app_commands.Choice(name="Minutes", value="minutes"),
            app_commands.Choice(name="Hours", value="hours"),
        ]
    )
    async def keyall(
        self,
        interaction: discord.Interaction,
        duration: app_commands.Range[int, 1, 10080],
        unit: app_commands.Choice[str],
        bonus: str = "More players online means more keys!",
    ):
        if not staff_check(interaction):
            return await interaction.response.send_message(
                "You don't have permission to use this command.", ephemeral=True
            )

        seconds = duration * (3600 if unit.value == "hours" else 60)
        if seconds > 604800:
            return await interaction.response.send_message(
                "The countdown cannot exceed 7 days.", ephemeral=True
            )

        ends_at = int(time.time()) + seconds
        embed = branded_embed(
            "🔑  MEGA KEYALL EVENT",
            "A special keyall is coming to **ELYTRIX SMP**. Get online and be ready!",
        )
        embed.add_field(
            name="⏳ KEYALL STARTS",
            value=f"<t:{ends_at}:F>  •  <t:{ends_at}:R>",
            inline=False,
        )
        embed.add_field(
            name="✨ BONUS",
            value=(bonus.strip() or "Get online and join the event!")[:900],
            inline=False,
        )
        add_server_fields(embed)
        if interaction.guild and interaction.guild.icon:
            embed.set_thumbnail(url=interaction.guild.icon.url)

        await interaction.response.send_message(
            content="@everyone",
            embed=embed,
            allowed_mentions=discord.AllowedMentions(
                everyone=True, users=False, roles=False
            ),
        )

    @app_commands.command(
        name="giveaway", description="Start a persistent ELYTRIX giveaway."
    )
    @app_commands.guild_only()
    @app_commands.describe(
        prize="What players can win",
        duration_minutes="How long the giveaway runs",
        winners="Number of winners",
    )
    async def giveaway(
        self,
        interaction: discord.Interaction,
        prize: str,
        duration_minutes: app_commands.Range[int, 1, 10080] = 60,
        winners: app_commands.Range[int, 1, 10] = 1,
    ):
        if not staff_check(interaction):
            return await interaction.response.send_message(
                "You don't have permission to use this command.", ephemeral=True
            )
        prize = prize.strip()
        if not prize or len(prize) > 100:
            return await interaction.response.send_message(
                "Prize must be between 1 and 100 characters.", ephemeral=True
            )
        if not isinstance(interaction.channel, (discord.TextChannel, discord.Thread)):
            return await interaction.response.send_message(
                "Run this command in a text channel.", ephemeral=True
            )

        await interaction.response.defer(ephemeral=True)
        ends_at = int(time.time()) + duration_minutes * 60
        embed = branded_embed(
            "🎉  ELYTRIX GIVEAWAY",
            f"**Prize:** {discord.utils.escape_markdown(prize)}\n\n"
            "Press the button below to enter. Good luck!",
        )
        embed.add_field(
            name="ENDS",
            value=f"<t:{ends_at}:F>  •  <t:{ends_at}:R>",
            inline=True,
        )
        embed.add_field(name="WINNERS", value=str(winners), inline=True)
        embed.add_field(name="HOST", value=interaction.user.mention, inline=True)
        add_server_fields(embed)

        message = await interaction.channel.send(embed=embed, view=GiveawayView())
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute(
                """
                INSERT INTO giveaways
                (message_id, guild_id, channel_id, host_id, prize, winners, ends_at, ended)
                VALUES (?, ?, ?, ?, ?, ?, ?, 0)
                """,
                (
                    message.id,
                    interaction.guild_id,
                    interaction.channel_id,
                    interaction.user.id,
                    prize,
                    winners,
                    ends_at,
                ),
            )
            await db.commit()

        await interaction.followup.send(
            f"Giveaway created: {message.jump_url}", ephemeral=True
        )

    @tasks.loop(seconds=15)
    async def finish_giveaways(self):
        now = int(time.time())
        async with aiosqlite.connect(DB_PATH) as db:
            async with db.execute(
                """
                SELECT message_id, channel_id, prize, winners
                FROM giveaways WHERE ended=0 AND ends_at<=?
                """,
                (now,),
            ) as cursor:
                due = await cursor.fetchall()

        for message_id, channel_id, prize, winner_count in due:
            try:
                channel = self.bot.get_channel(channel_id)
                if channel is None:
                    channel = await self.bot.fetch_channel(channel_id)
                message = await channel.fetch_message(message_id)

                async with aiosqlite.connect(DB_PATH) as db:
                    async with db.execute(
                        "SELECT user_id FROM giveaway_entries WHERE message_id=?",
                        (message_id,),
                    ) as cursor:
                        entries = [row[0] for row in await cursor.fetchall()]
                    await db.execute(
                        "UPDATE giveaways SET ended=1 WHERE message_id=?",
                        (message_id,),
                    )
                    await db.commit()

                selected = (
                    random.sample(entries, min(len(entries), winner_count))
                    if entries
                    else []
                )
                embed = (
                    message.embeds[0]
                    if message.embeds
                    else branded_embed("Giveaway ended")
                )
                embed.title = "🏁  GIVEAWAY ENDED"
                embed.colour = discord.Colour.dark_grey()
                result = (
                    ", ".join(f"<@{user_id}>" for user_id in selected)
                    if selected
                    else "No valid entries."
                )
                embed.add_field(name="RESULT", value=result, inline=False)
                await message.edit(embed=embed, view=None)

                if selected:
                    mentions = ", ".join(f"<@{user_id}>" for user_id in selected)
                    await channel.send(
                        f"🎉 Congratulations {mentions}! You won **{prize}**."
                    )
                else:
                    await channel.send(
                        f"The giveaway for **{prize}** ended with no entries."
                    )
            except discord.NotFound:
                log.warning("Giveaway message %s no longer exists.", message_id)
            except discord.Forbidden:
                log.exception("Missing permissions to finish giveaway %s", message_id)
            except Exception:
                log.exception("Unexpected giveaway error %s", message_id)

    @finish_giveaways.before_loop
    async def before_finish(self):
        await self.bot.wait_until_ready()


async def setup(bot: commands.Bot):
    bot.add_view(GiveawayView())
    await bot.add_cog(Announcements(bot))
