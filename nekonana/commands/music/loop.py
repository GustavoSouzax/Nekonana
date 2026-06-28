from __future__ import annotations

from discord.ext import commands

from nekonana.player import MusicPlayerRegistry


def build_loop_command(players: MusicPlayerRegistry) -> commands.Command:
    @commands.command(name="loop", aliases=("repeat", "l"))
    @commands.guild_only()
    async def loop(ctx: commands.Context) -> None:
        player = players.get(ctx.guild)
        enabled = player.toggle_loop()

        if enabled:
            await ctx.reply("Loop da faixa atual ativado.", mention_author=False)
            return

        await ctx.reply("Loop da faixa atual desativado.", mention_author=False)

    return loop
