from __future__ import annotations

import discord
from discord.ext import commands

from nekonana.player import MusicPlayerRegistry


def build_queue_command(players: MusicPlayerRegistry) -> commands.Command:
    @commands.command(name="queue", aliases=("q", "fila"))
    @commands.guild_only()
    async def queue(ctx: commands.Context) -> None:
        player = players.get(ctx.guild)
        tracks = player.queue_snapshot()

        embed = discord.Embed(title="Fila de musica", color=discord.Color.blurple())

        if player.current:
            embed.add_field(
                name="Tocando agora",
                value=f"**{player.current.title}**",
                inline=False,
            )

        if not tracks:
            embed.add_field(name="Proximas faixas", value="A fila esta vazia.", inline=False)
        else:
            lines = [
                f"`{index}.` {_track_link(track)}"
                for index, track in enumerate(tracks[:10], start=1)
            ]
            if len(tracks) > 10:
                lines.append(f"... e mais {len(tracks) - 10} faixa(s).")

            embed.add_field(name="Proximas faixas", value="\n".join(lines), inline=False)

        embed.set_footer(text=f"Loop: {'ativo' if player.loop_current else 'inativo'}")
        await ctx.reply(embed=embed, mention_author=False)

    return queue


def _track_link(track: object) -> str:
    if track.webpage_url:
        return f"[{track.title}]({track.webpage_url})"
    return f"**{track.title}**"
