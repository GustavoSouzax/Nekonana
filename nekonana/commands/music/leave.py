from __future__ import annotations

from discord.ext import commands

from nekonana.player import MusicPlayerRegistry


def build_leave_command(players: MusicPlayerRegistry) -> commands.Command:
    @commands.command(name="leave", aliases=("disconnect", "sair"))
    @commands.guild_only()
    async def leave(ctx: commands.Context) -> None:
        player = players.get(ctx.guild)
        await player.stop()
        await ctx.reply("Desconectado do canal de voz.", mention_author=False)

    return leave
