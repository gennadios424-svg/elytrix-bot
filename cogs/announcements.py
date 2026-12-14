from __future__ import annotations

import random
import time
import logging
import discord
from discord import app_commands
from discord.ext import commands, tasks

from config import MC_HOST, MC_PORT, MC_VERSION
from storage import DB_PATH
from cogs.common import branded_embed, add_server_fields, staff_check

log = logging.getLogger("elytrix.giveaways")


class GiveawayView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Enter giveaway", emoji="🎉", style=discord.ButtonStyle.primary,
        custom_id="elytrix:giveaway:enter",
    )
    async def enter(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.guild_id:
            return await interaction.response.send_message("Giveaways only work in a server.", ephemeral=True)
        async with __import__("aiosqlite").connect(DB_PATH) as db:
            async with db.execute(
                "SELECT ended FROM giveaways WHERE message_id = ?", (interaction.message.id,)
            ) as cursor:
                row = await cursor.fetchone()
            if not row or row[0]:
                return await interaction.response.send_message("This giveaway has ended.", ephemeral=True)
            try:
                await db.execute(
                    "INSERT INTO giveaway_entries (message_id, user_id) VALUES (?, ?)",
                    (interaction.message.id, interaction.user.id),
                )
                await db.commit()
                response = "You're in! Good luck."
            except Exception:
                response = "You're already entered."
        await interaction.response.send_message(response, ephemeral=True)


class Announcements(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.finish_giveaways.start()

    def cog_unload(self):
        self.finish_giveaways.cancel()

    @app_commands.command(name="keyall", description="Publish a branded keyall countdown in this channel.")
    @app_commands.describe(duration="Countdown length", unit="Minutes or hours", bonus="Optional bonus message")
    @app_commands.choices(unit=[
        app_commands.Choice(name="Minutes", value="minutes"),
        app_commands.Choice(name="Hours", value="hours"),
    ])
    async def keyall(
        self, interaction: discord.Interaction, duration: app_commands.Range[int, 1, 10080],
        unit: app_commands.Choice[str], bonus: str = "More players online means more keys!",
    ):
        if not staff_check(interaction):
            return await interaction.response.send_message("You don't have permission to use this command.", ephemeral=True)
        seconds = duration * (3600 if unit.value == "hours" else 60)
        if seconds > 604800:
            return await interaction.response.send_message("The countdown cannot exceed 7 days.", ephemeral=True)
        ends_at = int(time.time()) + seconds
        embed = branded_embed("🔑  MEGA KEYALL EVENT", "A special keyall is coming to ELYTRIX SMP. Get online and be ready!")
        embed.add_field(name="⏳ KEYALL STARTS", value=f"<t:{ends_at}:F>  •  <t:{ends_at}:R>", inline=False)
        embed.add_field(name="✨ BONUS", value=bonus[:900], inline=False)
        add_server_fields(embed)
        embed.set_thumbnail(url=interaction.guild.icon.url if interaction.guild and interaction.guild.icon else discord.Embed.Empty)
        await interaction.response.send_message(
            content="@everyone", embed=embed,
            allowed_mentions=discord.AllowedMentions(everyone=True, users=False, roles=False),
        )

    @app_commands.command(name="giveaway", description="Start a persistent server giveaway.")
    @app_commands.describe(prize="What players can win", duration_minutes="How long it runs", winners="Number of winners")
    async def giveaway(
        self, interaction: discord.Interaction, prize: app_commands.Range[str, 1, 100],
        duration_minutes: app_commands.Range[int, 1, 10080] = 60,
        winners: app_commands.Range[int, 1, 10] = 1,
    ):
        if not staff_check(interaction):
            return await interaction.response.send_message("You don't have permission to use this command.", ephemeral=True)
        await interaction.response.defer(ephemeral=True)
        ends_at = int(time.time()) + duration_minutes * 60
        embed = branded_embed("🎉  ELYTRIX GIVEAWAY", f"**Prize:** {prize}\n\nPress the button below to enter.")
        embed.add_field(name="ENDS", value=f"<t:{ends_at}:F>  •  <t:{ends_at}:R>", inline=True)
        embed.add_field(name="WINNERS", value=str(winners), inline=True)
        embed.add_field(name="HOST", value=interaction.user.mention, inline=True)
        add_server_fields(embed)
        view = GiveawayView()
        message = await interaction.channel.send(embed=embed, view=view)
        async with __import__("aiosqlite").connect(DB_PATH) as db:
            await db.execute(
                """INSERT INTO giveaways
                (message_id, guild_id, channel_id, host_id, prize, winners, ends_at, ended)
                VALUES (?, ?, ?, ?, ?, ?, ?, 0)""",
                (message.id, interaction.guild_id, interaction.channel_id, interaction.user.id, prize, winners, ends_at),
            )
            await db.commit()
        await interaction.followup.send(f"Giveaway created: {message.jump_url}", ephemeral=True)

    @tasks.loop(seconds=15)
    async def finish_giveaways(self):
        import aiosqlite
        now = int(time.time())
        async with aiosqlite.connect(DB_PATH) as db:
            async with db.execute(
                "SELECT message_id, channel_id, prize, winners FROM giveaways WHERE ended=0 AND ends_at<=?",
                (now,),
            ) as cursor:
                due = await cursor.fetchall()
        for message_id, channel_id, prize, winner_count in due:
            try:
                channel = self.bot.get_channel(channel_id) or await self.bot.fetch_channel(channel_id)
                message = await channel.fetch_message(message_id)
                async with aiosqlite.connect(DB_PATH) as db:
                    async with db.execute(
                        "SELECT user_id FROM giveaway_entries WHERE message_id=?", (message_id,)
                    ) as cursor:
                        entries = [row[0] for row in await cursor.fetchall()]
                    await db.execute("UPDATE giveaways SET ended=1 WHERE message_id=?", (message_id,))
                    await db.commit()
                winners = random.sample(entries, min(len(entries), winner_count)) if entries else []
                embed = message.embeds[0] if message.embeds else branded_embed("Giveaway ended")
                embed.title = "🏁  GIVEAWAY ENDED"
                embed.colour = discord.Colour.dark_grey()
                embed.add_field(name="RESULT", value=", ".join(f"<@{uid}>" for uid in winners) if winners else "No valid entries.", inline=False)
                await message.edit(embed=embed, view=None)
                if winners:
                    await channel.send(f"🎉 Congratulations {', '.join(f'<@{uid}>' for uid in winners)}! You won **{prize}**.")
                else:
                    await channel.send(f"The giveaway for **{prize}** ended with no entries.")
            except (discord.NotFound, discord.Forbidden, discord.HTTPException):
                log.exception("Could not finish giveaway %s", message_id)
            except Exception:
                log.exception("Unexpected giveaway error %s", message_id)

    @finish_giveaways.before_loop
    async def before_finish(self):
        await self.bot.wait_until_ready()


async def setup(bot: commands.Bot):
    bot.add_view(GiveawayView())
    await bot.add_cog(Announcements(bot))
