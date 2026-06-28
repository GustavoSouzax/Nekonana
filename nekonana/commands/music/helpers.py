from __future__ import annotations

import discord
from discord.ext import commands


def author_voice_channel(ctx: commands.Context) -> discord.VoiceChannel | None:
    voice = getattr(ctx.author, "voice", None)
    channel = getattr(voice, "channel", None)
    if isinstance(channel, discord.VoiceChannel):
        return channel
    return None
