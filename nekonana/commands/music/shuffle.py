from __future__ import annotations

from discord.ext import commands

from nekonana.player import MusicPlayerRegistry


def build_shuffle_command(players: MusicPlayerRegistry) -> commands.Command:
    @commands.command(name="shuffle", aliases=("embaralhar",))
    @commands.guild_only()
    async def shuffle(ctx: commands.Context) -> None:
        player = players.get(ctx.guild)
        total = player.shuffle_queue()

        if total < 2:
            await ctx.reply("Preciso de pelo menos 2 faixas na fila.", mention_author=False)
            return

        await ctx.reply(f"Fila embaralhada com **{total}** faixa(s).", mention_author=False)

    return shuffle
