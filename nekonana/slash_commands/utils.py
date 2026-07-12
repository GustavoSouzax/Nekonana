from __future__ import annotations

import platform
import time

import discord
from discord import app_commands
from discord.ext import commands

from nekonana.embeds import help_embed


def setup_utils_slash_commands(bot: commands.Bot) -> None:
    @app_commands.command(name="help", description="Mostra a lista de comandos.")
    async def help_command(interaction: discord.Interaction) -> None:
        await interaction.response.send_message(
            embed=help_embed("/", slash=True),
            ephemeral=True,
        )

    @app_commands.command(name="ping", description="Mostra a latencia do bot.")
    async def ping(interaction: discord.Interaction) -> None:
        started_at = time.perf_counter()
        await interaction.response.send_message("Calculando latencia...")
        roundtrip_ms = (time.perf_counter() - started_at) * 1000
        gateway_ms = interaction.client.latency * 1000

        embed = discord.Embed(
            title="Pong!",
            color=discord.Color.blurple(),
        )
        embed.add_field(name="Gateway", value=f"{gateway_ms:.0f} ms", inline=True)
        embed.add_field(name="Resposta", value=f"{roundtrip_ms:.0f} ms", inline=True)
        embed.add_field(
            name="Servidor",
            value=interaction.guild.name if interaction.guild else "Mensagem direta",
            inline=False,
        )
        embed.add_field(
            name="Shard",
            value=str(interaction.guild.shard_id if interaction.guild else "0"),
            inline=True,
        )
        embed.add_field(name="Python", value=platform.python_version(), inline=True)
        embed.add_field(name="discord.py", value=discord.__version__, inline=True)

        await interaction.edit_original_response(content=None, embed=embed)

    bot.tree.add_command(help_command)
    bot.tree.add_command(ping)
