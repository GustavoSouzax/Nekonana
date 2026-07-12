from __future__ import annotations

from discord.ext import commands

from nekonana.embeds import help_embed


def build_help_command() -> commands.Command:
    @commands.command(name="help", aliases=("ajuda", "commands", "comandos"))
    async def help_command(ctx: commands.Context) -> None:
        await ctx.reply(
            embed=help_embed(_prefix_for(ctx)),
            mention_author=False,
        )

    return help_command


def _prefix_for(ctx: commands.Context) -> str:
    prefix = ctx.clean_prefix
    if prefix.endswith(" "):
        return prefix.strip()
    return prefix
