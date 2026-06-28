from __future__ import annotations

from discord.ext import commands

from nekonana.player import MusicPlayerRegistry


def build_clear_command(players: MusicPlayerRegistry) -> commands.Command:
    @commands.command(name="clear", aliases=("clearqueue", "limpar"))
    @commands.guild_only()
    async def clear(ctx: commands.Context) -> None:
        player = players.get(ctx.guild)
        removed = player.clear_queue()

        if removed == 0:
            await ctx.reply("A fila ja esta vazia.", mention_author=False)
            return

        await ctx.reply(f"Removi **{removed}** faixa(s) da fila.", mention_author=False)

    return clear
