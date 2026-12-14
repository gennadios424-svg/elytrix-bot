from __future__ import annotations
import logging
import discord
from discord.ext import commands
from config import TOKEN, GUILD_ID
from storage import initialize

logging.basicConfig(level=logging.INFO,format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",handlers=[logging.FileHandler("elytrix.log",encoding="utf-8"),logging.StreamHandler()])
log=logging.getLogger("elytrix")

class ElytrixBot(commands.Bot):
    async def setup_hook(self):
        await initialize()
        for extension in ("cogs.announcements","cogs.community","cogs.serverinfo","cogs.info"):
            try:
                await self.load_extension(extension)
                log.info("Loaded extension: %s",extension)
            except Exception:
                log.exception("Failed to load extension: %s",extension)
                raise
        if GUILD_ID:
            guild=discord.Object(id=GUILD_ID)
            self.tree.copy_global_to(guild=guild)
            synced=await self.tree.sync(guild=guild)
            log.info("Synced %s commands to guild %s",len(synced),GUILD_ID)
        else:
            synced=await self.tree.sync()
            log.info("Synced %s global commands",len(synced))

intents=discord.Intents.default()
intents.members=True
intents.message_content=False
bot=ElytrixBot(command_prefix=commands.when_mentioned,intents=intents)

@bot.event
async def on_ready():
    if bot.user:
        log.info("Connected as %s (%s)",bot.user,bot.user.id)
        await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.playing,name="ELYTRIX SMP • Java & Bedrock"))

@bot.tree.error
async def on_app_command_error(interaction,error):
    log.error("Application command failed",exc_info=error)
    try:
        msg="Something went wrong while running that command. The error has been logged."
        if interaction.response.is_done(): await interaction.followup.send(msg,ephemeral=True)
        else: await interaction.response.send_message(msg,ephemeral=True)
    except discord.HTTPException: pass

if __name__=="__main__":
    if not TOKEN: raise RuntimeError("DISCORD_TOKEN is missing. Create a private .env file using .env.example.")
    bot.run(TOKEN,log_handler=None)
