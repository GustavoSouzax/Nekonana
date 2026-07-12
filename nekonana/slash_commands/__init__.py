from __future__ import annotations

from discord.ext import commands

from nekonana.player import MusicPlayerRegistry

from .music import setup_music_slash_commands
from .utils import setup_utils_slash_commands


async def setup_slash_commands(
    bot: commands.Bot,
    players: MusicPlayerRegistry,
) -> None:
    setup_music_slash_commands(bot, players)
    setup_utils_slash_commands(bot)
