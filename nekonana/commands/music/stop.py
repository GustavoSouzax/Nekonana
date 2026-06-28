from __future__ import annotations

from discord.ext import commands

from nekonana.player import MusicPlayerRegistry


def build_stop_command(players: MusicPlayerRegistry) -> commands.Command:
    @commands.command(name="stop", aliases=("parar",))
    @commands.guild_only()
    async def stop(ctx: commands.Context) -> None:
        player = players.get(ctx.guild)
        stopped = player.stop_playback()

        if stopped:
            await ctx.reply("Musica parada e fila limpa.", mention_author=False)
            return

        await ctx.reply("Fila limpa. Nao havia musica tocando.", mention_author=False)

    return stop
