from __future__ import annotations

from discord.ext import commands


def build_example_command() -> commands.Command:
    @commands.command(name="example", aliases=("ex",))
    @commands.guild_only()
    async def example(ctx: commands.Context) -> None:
        await ctx.reply("Comando de exemplo.", mention_author=False)

    return example
