from __future__ import annotations

from discord.ext import commands

from nekonana.player import MusicPlayerRegistry


def build_resume_command(players: MusicPlayerRegistry) -> commands.Command:
    @commands.command(name="resume")
    @commands.guild_only()
    async def resume(ctx: commands.Context) -> None:
        player = players.get(ctx.guild)
        if player.resume():
            await ctx.reply("Retomando.", mention_author=False)
            return

        await ctx.reply("Nao ha musica pausada agora.", mention_author=False)

    return resume
