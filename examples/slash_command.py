from __future__ import annotations

import discord
from discord import app_commands


def register_example_slash_command(tree: app_commands.CommandTree) -> None:
    @tree.command(name="example", description="Comando slash de exemplo")
    async def example(interaction: discord.Interaction) -> None:
        await interaction.response.send_message("Slash command de exemplo.")
