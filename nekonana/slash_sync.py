from __future__ import annotations

import asyncio
import logging

import discord
from discord.ext import commands

from .config import load_settings
from .player import MusicPlayerRegistry
from .resolver import MusicResolver
from .slash_commands import setup_slash_commands


LOGGER = logging.getLogger(__name__)


def build_sync_bot() -> commands.Bot:
    settings = load_settings()
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )

    bot = commands.Bot(command_prefix=settings.command_prefix, intents=discord.Intents.none())
    resolver = MusicResolver(settings)
    players = MusicPlayerRegistry(bot, resolver, settings)

    async def setup_hook() -> None:
        await setup_slash_commands(bot, players)

    @bot.event
    async def on_ready() -> None:
        LOGGER.info("Logado como %s. Sincronizando slash commands...", bot.user)

        await _sync_global_commands(bot)

        if settings.guild_id is not None:
            await _sync_guild_commands(bot, settings.guild_id)

        await bot.close()

    bot.setup_hook = setup_hook  # type: ignore[method-assign]
    return bot


async def start() -> None:
    settings = load_settings()
    bot = build_sync_bot()
    async with bot:
        await bot.start(settings.discord_token)


def run() -> None:
    asyncio.run(start())


async def _sync_global_commands(bot: commands.Bot) -> None:
    synced = await bot.tree.sync()
    LOGGER.info("%s slash commands globais sincronizados.", len(synced))


async def _sync_guild_commands(bot: commands.Bot, guild_id: int) -> None:
    guild = discord.Object(id=guild_id)
    bot.tree.clear_commands(guild=guild)
    bot.tree.copy_global_to(guild=guild)
    synced = await bot.tree.sync(guild=guild)
    LOGGER.info(
        "%s slash commands sincronizados no servidor %s.",
        len(synced),
        guild_id,
    )
