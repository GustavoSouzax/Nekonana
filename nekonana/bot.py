from __future__ import annotations

import asyncio
import logging

import discord
from discord.ext import commands

from .commands import setup_prefix_commands
from .config import Settings, load_settings
from .player import MusicPlayerRegistry
from .resolver import MusicResolver
from .slash_commands import setup_slash_commands


LOGGER = logging.getLogger(__name__)


def build_bot(
    settings: Settings | None = None,
    *,
    load_prefix_commands: bool = True,
) -> commands.Bot:
    settings = settings or load_settings()
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )

    intents = discord.Intents.default()
    intents.message_content = True
    intents.voice_states = True

    bot = commands.Bot(
        command_prefix=commands.when_mentioned_or(settings.command_prefix),
        case_insensitive=True,
        intents=intents,
        help_command=None,
    )

    resolver = MusicResolver(settings)
    players = MusicPlayerRegistry(bot, resolver, settings)
    bot.players = players  # type: ignore[attr-defined]

    @bot.event
    async def on_ready() -> None:
        """Atividade pode ser listening, watching, playing ou streaming."""
        await bot.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.listening,
                name=f"{settings.command_prefix}help",
            )
        )
        LOGGER.info("Logado como %s (ID: %s)", bot.user, bot.user.id if bot.user else "?")

    @bot.event
    async def on_command_error(
        ctx: commands.Context,
        error: commands.CommandError,
    ) -> None:
        if isinstance(error, commands.CommandNotFound):
            return

        if isinstance(error, commands.NoPrivateMessage):
            await ctx.reply("Este comando so funciona em servidores.", mention_author=False)
            return

        LOGGER.error(
            "Erro ao executar comando",
            exc_info=(type(error), error, error.__traceback__),
        )
        await ctx.reply("Algo deu errado ao executar o comando.", mention_author=False)

    async def setup_hook() -> None:
        if load_prefix_commands:
            await setup_prefix_commands(bot, players)

        await setup_slash_commands(bot, players)

    async def close() -> None:
        await players.close_all()
        await commands.Bot.close(bot)

    bot.setup_hook = setup_hook  # type: ignore[method-assign]
    bot.close = close  # type: ignore[method-assign]
    return bot


async def start() -> None:
    settings = load_settings()
    bot = build_bot(settings)
    async with bot:
        await bot.start(settings.discord_token)


def run() -> None:
    asyncio.run(start())
