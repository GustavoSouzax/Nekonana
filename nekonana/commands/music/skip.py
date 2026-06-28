from __future__ import annotations

from discord.ext import commands

from nekonana.player import MusicPlayerRegistry


def build_skip_command(players: MusicPlayerRegistry) -> commands.Command:
    @commands.command(name="skip", aliases=("s",))
    @commands.guild_only()
    async def skip(ctx: commands.Context) -> None:
        player = players.get(ctx.guild)
        if player.skip():
            await ctx.reply("Pulando para a proxima faixa.", mention_author=False)
            return

        await ctx.reply("Nao ha faixa para pular.", mention_author=False)

    return skip
