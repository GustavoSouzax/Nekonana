from __future__ import annotations

from discord.ext import commands

from . import fun, moderation, music, utils
from nekonana.player import MusicPlayerRegistry


async def setup_prefix_commands(
    bot: commands.Bot,
    players: MusicPlayerRegistry,
) -> None:
    await music.setup(bot, players)
    await utils.setup(bot)
    await moderation.setup(bot)
    await fun.setup(bot)
