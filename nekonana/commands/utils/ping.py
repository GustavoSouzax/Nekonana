from __future__ import annotations

import platform
import time

import discord
from discord.ext import commands


def build_ping_command() -> commands.Command:
    @commands.command(name="ping", aliases=("latency",))
    async def ping(ctx: commands.Context) -> None:
        started_at = time.perf_counter()
        message = await ctx.reply("Calculando latencia...", mention_author=False)
        roundtrip_ms = (time.perf_counter() - started_at) * 1000
        gateway_ms = ctx.bot.latency * 1000

        embed = discord.Embed(
            title="Pong!",
            color=discord.Color.blurple(),
        )
        embed.add_field(name="Gateway", value=f"{gateway_ms:.0f} ms", inline=True)
        embed.add_field(name="Resposta", value=f"{roundtrip_ms:.0f} ms", inline=True)
        embed.add_field(
            name="Servidor",
            value=ctx.guild.name if ctx.guild else "Mensagem direta",
            inline=False,
        )
        embed.add_field(
            name="Shard",
            value=str(ctx.guild.shard_id if ctx.guild else ctx.bot.shard_id),
            inline=True,
        )
        embed.add_field(name="Python", value=platform.python_version(), inline=True)
        embed.add_field(name="discord.py", value=discord.__version__, inline=True)

        await message.edit(content=None, embed=embed)

    return ping
