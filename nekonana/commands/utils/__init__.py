from __future__ import annotations

from discord.ext import commands

from .help import build_help_command
from .ping import build_ping_command


async def setup(bot: commands.Bot) -> None:
    bot.add_command(build_help_command())
    bot.add_command(build_ping_command())
