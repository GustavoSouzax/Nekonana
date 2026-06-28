from __future__ import annotations

from discord.ext import commands

from nekonana.player import MusicPlayerRegistry


def build_remove_command(players: MusicPlayerRegistry) -> commands.Command:
    @commands.command(name="remove", aliases=("rm", "remover"))
    @commands.guild_only()
    async def remove(ctx: commands.Context, position: int) -> None:
        player = players.get(ctx.guild)
        removed = player.remove_from_queue(position)

        if removed is None:
            await ctx.reply("Informe uma posicao valida da fila.", mention_author=False)
            return

        await ctx.reply(f"Removido da fila: **{removed.title}**", mention_author=False)

    @remove.error
    async def remove_error(
        ctx: commands.Context,
        error: commands.CommandError,
    ) -> None:
        if isinstance(error, commands.MissingRequiredArgument | commands.BadArgument):
            await ctx.reply("Use: `!remove <posicao>`", mention_author=False)
            return

        raise error

    return remove
