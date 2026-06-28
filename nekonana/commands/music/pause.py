from __future__ import annotations

from discord.ext import commands

from nekonana.player import MusicPlayerRegistry


def build_pause_command(players: MusicPlayerRegistry) -> commands.Command:
    @commands.command(name="pause")
    @commands.guild_only()
    async def pause(ctx: commands.Context) -> None:
        player = players.get(ctx.guild)
        if player.pause():
            await ctx.reply("Pausado.", mention_author=False)
            return

        await ctx.reply("Nao ha musica tocando agora.", mention_author=False)

    return pause
