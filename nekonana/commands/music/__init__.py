from __future__ import annotations

from discord.ext import commands

from nekonana.player import MusicPlayerRegistry

from .clear import build_clear_command
from .leave import build_leave_command
from .loop import build_loop_command
from .nowplaying import build_nowplaying_command
from .pause import build_pause_command
from .play import build_play_command
from .queue import build_queue_command
from .remove import build_remove_command
from .resume import build_resume_command
from .shuffle import build_shuffle_command
from .skip import build_skip_command
from .stop import build_stop_command
from .volume import build_volume_command


async def setup(bot: commands.Bot, players: MusicPlayerRegistry) -> None:
    bot.add_command(build_play_command(players))
    bot.add_command(build_pause_command(players))
    bot.add_command(build_resume_command(players))
    bot.add_command(build_skip_command(players))
    bot.add_command(build_loop_command(players))
    bot.add_command(build_queue_command(players))
    bot.add_command(build_nowplaying_command(players))
    bot.add_command(build_clear_command(players))
    bot.add_command(build_remove_command(players))
    bot.add_command(build_shuffle_command(players))
    bot.add_command(build_stop_command(players))
    bot.add_command(build_leave_command(players))
    bot.add_command(build_volume_command(players))
