from __future__ import annotations

import asyncio
import logging

import discord
from discord.ext import commands

from .config import load_settings
from .slash_commands import setup_slash_commands


LOGGER = logging.getLogger(__name__)


def build_sync_bot() -> commands.Bot:
    settings = load_settings()
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )

    bot = commands.Bot(command_prefix=settings.command_prefix, intents=discord.Intents.none())

    @bot.event
    async def on_ready() -> None:
        LOGGER.info("Logado como %s. Sincronizando slash commands...", bot.user)

        await setup_slash_commands(bot)

        if settings.guild_id is not None:
            guild = discord.Object(id=settings.guild_id)
            bot.tree.clear_commands(guild=guild)
            bot.tree.copy_global_to(guild=guild)
            synced = await bot.tree.sync(guild=guild)
            LOGGER.info(
                "%s slash commands sincronizados no servidor %s.",
                len(synced),
                settings.guild_id,
            )
        else:
            synced = await bot.tree.sync()
            LOGGER.info("%s slash commands globais sincronizados.", len(synced))

        await bot.close()

    return bot


async def start() -> None:
    settings = load_settings()
    bot = build_sync_bot()
    async with bot:
        await bot.start(settings.discord_token)


def run() -> None:
    asyncio.run(start())
