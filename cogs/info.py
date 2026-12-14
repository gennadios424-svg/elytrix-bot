from __future__ import annotations
import time, aiosqlite, discord
from discord import app_commands
from discord.ext import commands
from storage import DB_PATH
from cogs.common import branded_embed, admin_check, staff_check, set_art
GOAL=5000
def bar(n):
    f=min(18,round(min(n/GOAL,1)*18)); return "🟦"*f+"⬛"*(18-f)
class Information(commands.Cog):
    donate=app_commands.Group(name="donate",description="View or record community donations.")
    def __init__(self,bot): self.bot=bot
    @app_commands.command(name="help",description="Browse ELYTRIX bot commands.")
    @app_commands.guild_only()
    async def help_cmd(self,i:discord.Interaction):
        e=branded_embed("✦ ELYTRIX COMMAND CENTER","Your quick guide to the server bot.")
        e.add_field(name="🎉 COMMUNITY",value="`/giveaway` · `/donate show` · `/rules`",inline=False)
        e.add_field(name="📣 EVENTS",value="`/keyall` · `/updates` *(staff)*",inline=False)
        e.add_field(name="🛠 MANAGEMENT",value="`/welcome setup` · `/welcome test` · `/serverinfo` · `/mediainfo` *(admin)*\n`/donate add` *(staff)*",inline=False)
        await i.response.send_message(embed=e,ephemeral=True)
    @app_commands.command(name="rules",description="Read ELYTRIX TikTok community rules.")
    @app_commands.guild_only()
    async def rules(self,i:discord.Interaction):
        e=branded_embed("✦ ELYTRIX COMMUNITY RULES","Current rules for our **TikTok community and content**.")
        for title,desc in [("01 · RESPECT","Treat viewers and creators respectfully. No harassment, hate or targeted abuse."),("02 · SAFETY","No threats, dangerous challenges or sharing private personal information."),("03 · NO SCAMS","No spam, fake giveaways, scams or misleading links."),("04 · CONTENT","Keep comments and live chat relevant. Follow TikTok's platform rules and moderation decisions."),("05 · REPORT","Report problems to moderators instead of escalating public arguments.")]: e.add_field(name=title,value=desc,inline=False)
        await i.response.send_message(embed=e)
    @donate.command(name="show",description="Show the €50 community goal and donor board.")
    @app_commands.guild_only()
    async def donate_show(self,i:discord.Interaction):
        async with aiosqlite.connect(DB_PATH) as db:
            async with db.execute("SELECT total_cents FROM donation_totals WHERE guild_id=?",(i.guild_id,)) as c: row=await c.fetchone()
            async with db.execute("SELECT user_label,SUM(amount_cents) FROM donations WHERE guild_id=? GROUP BY user_label ORDER BY SUM(amount_cents) DESC LIMIT 8",(i.guild_id,)) as c: donors=await c.fetchall()
        total=row[0] if row else 0; pct=min(100,round(total/GOAL*100))
        e=branded_embed("💙 ELYTRIX COMMUNITY GOAL","Every contribution moves the community closer to the goal.")
        e.add_field(name="FUNDING PROGRESS",value=f"**€{total/100:.2f} / €50.00** · **{pct}%**\n{bar(total)}",inline=False)
        e.add_field(name="✦ DONATORS",value="\n".join(f"**{x}.** {discord.utils.escape_markdown(n)} — €{v/100:.2f}" for x,(n,v) in enumerate(donors,1)) if donors else "Be the first to support ELYTRIX. 💙",inline=False)
        e.set_footer(text="ELYTRIX SMP  •  Thank you for supporting the community")
        set_art(e,"donate-banner")
        await i.response.send_message(embed=e)
    @donate.command(name="add",description="Record a received donation and thank the supporter.")
    @app_commands.guild_only()
    async def donate_add(self,i:discord.Interaction,amount:app_commands.Range[float,0.01,5000],member:str):
        if not staff_check(i): return await i.response.send_message("Only staff can record donations.",ephemeral=True)
        name=member.strip().removeprefix("member:").strip()
        if not name or len(name)>40: return await i.response.send_message("Enter a donator name (up to 40 characters).",ephemeral=True)
        cents=round(amount*100)
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute("INSERT INTO donations (guild_id,user_label,amount_cents,created_at) VALUES (?,?,?,?)",(i.guild_id,name,cents,int(time.time())))
            await db.execute("INSERT INTO donation_totals (guild_id,total_cents) VALUES (?,?) ON CONFLICT(guild_id) DO UPDATE SET total_cents=total_cents+excluded.total_cents",(i.guild_id,cents)); await db.commit()
            async with db.execute("SELECT total_cents FROM donation_totals WHERE guild_id=?",(i.guild_id,)) as c: total=(await c.fetchone())[0]
        e=branded_embed("💙 A HUGE THANK YOU!",f"**{discord.utils.escape_markdown(name)}** contributed **€{amount:.2f}** to ELYTRIX.\n\nYour support means a lot to the whole community.")
        e.add_field(name="COMMUNITY GOAL · €50",value=f"**€{total/100:.2f} / €50.00** · **{min(100,round(total/GOAL*100))}%**\n{bar(total)}",inline=False)
        await i.response.send_message(embed=e)
    @app_commands.command(name="updates",description="Publish a regular or major ELYTRIX update.")
    @app_commands.guild_only()
    @app_commands.choices(significant=[app_commands.Choice(name="Yes — major update",value="yes"),app_commands.Choice(name="No — regular update",value="no")])
    async def updates(self,i:discord.Interaction,info:str,significant:app_commands.Choice[str]):
        if not staff_check(i): return await i.response.send_message("Only staff can publish updates.",ephemeral=True)
        info=info.strip()
        if not info or len(info)>1800: return await i.response.send_message("Update must be 1–1800 characters.",ephemeral=True)
        major=significant.value=="yes"; e=branded_embed("🚨 ELYTRIX · MAJOR UPDATE" if major else "✦ ELYTRIX · SERVER UPDATE",info,colour=discord.Colour.gold() if major else discord.Colour.from_rgb(44,119,255))
        e.add_field(name="UPDATE TYPE",value="**SIGNIFICANT**" if major else "Regular update",inline=True)
        await i.response.send_message(content="@everyone" if major else None,embed=e,allowed_mentions=discord.AllowedMentions(everyone=major,users=False,roles=False))
    @app_commands.command(name="mediainfo",description="View private TikTok media targets (management only).")
    @app_commands.guild_only()
    async def mediainfo(self,i:discord.Interaction):
        if not admin_check(i): return await i.response.send_message("Media targets are reserved for owner/admin roles.",ephemeral=True)
        e=branded_embed("📈 ELYTRIX · MEDIA TARGETS","Current platform: **TikTok only**. These are internal targets, not guaranteed results.")
        e.add_field(name="🎬 VIDEO VIEWS",value="**1,000** per video",inline=True); e.add_field(name="👥 FOLLOWERS",value="**125**",inline=True); e.add_field(name="🔴 LIVE VIEWERS",value="**5–10** average",inline=True)
        e.add_field(name="CONTENT FOCUS",value="Consistent uploads, strong openings, genuine engagement and safe community interaction.",inline=False)
        await i.response.send_message(embed=e,ephemeral=True)
async def setup(bot): await bot.add_cog(Information(bot))
