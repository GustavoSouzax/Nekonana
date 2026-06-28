from __future__ import annotations

from discord.ext import commands

from nekonana.embeds import now_playing_embed
from nekonana.player import MusicPlayerRegistry


def build_nowplaying_command(players: MusicPlayerRegistry) -> commands.Command:
    @commands.command(name="nowplaying", aliases=("np", "tocando"))
    @commands.guild_only()
    async def nowplaying(ctx: commands.Context) -> None:
        player = players.get(ctx.guild)
        if player.current is None:
            await ctx.reply("Nao ha musica tocando agora.", mention_author=False)
            return

        await ctx.reply(
            embed=now_playing_embed(
                player.current,
                player.current_stream,
                loop_enabled=player.loop_current,
                volume=player.volume,
            ),
            mention_author=False,
        )

    return nowplaying
