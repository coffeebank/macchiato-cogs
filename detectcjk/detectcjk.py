from redbot.core import Config, commands, checks
import asyncio
import aiohttp
import discord
from discord import Webhook, SyncWebhook
import random
import re

class Detectcjk(commands.Cog):
    """Detect CJK and deletes the message"""

    def __init__(self, bot):
        self.bot = bot
        self.config = Config.get_conf(self, identifier=1419168737092964455)
        default_guild = {
            "detectCjkEnabled": False,
            "detectCjkChannels": []
        }
        self.config.register_guild(**default_guild)

    # This cog does not store any End User Data
    async def red_get_data_for_user(self, *, user_id: int):
        return {}
    async def red_delete_data_for_user(self, *, requester, user_id: int) -> None:
        pass

    @commands.guild_only()
    @commands.hybrid_group(name="detectcjk")
    @commands.has_permissions(manage_guild=True)
    @commands.bot_has_permissions(manage_messages=True)
    async def detectcjk(self, ctx: commands.Context):
        """Detect CJK and deletes the message
        """
        if not ctx.invoked_subcommand:
            pass

    @detectcjk.command(name="toggle", aliases=["enable"])
    async def detectcjk_toggle(self, ctx):
        """Turn the bot on/off
        """
        status = await self.config.guild(ctx.guild).detectCjkEnabled()
        try:
            await self.config.guild(ctx.guild).detectCjkEnabled.set(not status)
            await ctx.send(f"detectCjkEnabled now set to **{not status}**")
        except Exception:
            return await ctx.send("Error, please contact the dev 😵")
        
    @detectcjk.command(name="add")
    async def detectcjk_add(self, ctx, channel_id: int):
        """Add channel (by ID only)
        """
        channels = await self.config.guild(ctx.guild).detectCjkChannels()
        if channels is None:
            channels = []
        channels.append(channel_id)
        try:
            await self.config.guild(ctx.guild).detectCjkChannels.set(channels)
            await ctx.send(f"detectCjkChannels now set to **{str(channels)}**")
        except Exception:
            return await ctx.send("Error, please contact the dev 😵")
        
    @detectcjk.command(name="remove")
    async def detectcjk_remove(self, ctx, channel_id: int):
        """Remove channel (by ID only)
        """
        channels = await self.config.guild(ctx.guild).detectCjkChannels()
        channels_new = channels.remove(channel_id)
        try:
            await self.config.guild(ctx.guild).detectCjkEnabled.set(channels_new)
            await ctx.send(f"detectCjkChannels now set to **{str(channels_new)}**")
        except Exception:
            return await ctx.send("Error, please contact the dev 😵")


    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if not message.guild:
            return
        
        enabled = await self.config.guild(message.guild).detectCjkEnabled()
        if not enabled:
            return
        
        channels = await self.config.guild(message.guild).detectCjkChannels()
        if int(message.channel.id) not in channels:
            return

        # Pattern covers all specified CJK blocks
        CJK_PATTERN = re.compile(
            r'['
            '\u4E00-\u9FFF'           # CJK Unified Ideographs
            '\u3400-\u4DBF'           # Extension A
            '\U00020000-\U0002A6DF'   # Extension B
            '\U0002A700-\U0002B73F'   # Extension C
            '\U0002B740-\U0002B81F'   # Extension D
            '\U0002B820-\U0002CEAF'   # Extension E
            '\U0002CEB0-\U0002EBEF'   # Extension F
            '\U00030000-\U0003134F'   # Extension G
            '\U00031350-\U000323AF'   # Extension H
            '\uF900-\uFAFF'           # Compatibility Ideographs
            '\U0002F800-\U0002FA1F'   # Compatibility Ideographs Supplement
            '\u2F00-\u2FDF'           # Kangxi Radicals
            '\u2E80-\u2EFF'           # Radicals Supplement
            ']'
        )

        if CJK_PATTERN.search(message.content):
            try:
                await message.delete()
            except discord.Forbidden:
                pass  # Handle insufficient permissions
