from __future__ import annotations

from itertools import groupby

import discord

from .help_catalog import HELP_COMMANDS
from .models import Stream, Track


EMBED_MUSIC = 0xFF1F2D


# Music embeds


def added_track_embed(track: Track, queue_position: int | None) -> discord.Embed:
    embed = discord.Embed(
        description=f":dvd: | Adicionado {_track_link(track.title, track.webpage_url)}",
        color=EMBED_MUSIC,
    )
    _apply_requested_footer(embed, track.requested_by)

    if track.thumbnail_url:
        embed.set_thumbnail(url=track.thumbnail_url)

    embed.add_field(name="Tempo", value=_format_duration(track.duration), inline=True)
    embed.add_field(
        name="Posicao",
        value=str(queue_position) if queue_position is not None else "Tocando agora",
        inline=True,
    )
    return embed


def added_playlist_embed(tracks: list[Track], queue_start: int | None) -> discord.Embed:
    first_track = tracks[0]
    embed = discord.Embed(
        description=f":dvd: | Adicionadas **{len(tracks)}** faixas a fila",
        color=EMBED_MUSIC,
    )
    _apply_requested_footer(embed, first_track.requested_by)

    if first_track.thumbnail_url:
        embed.set_thumbnail(url=first_track.thumbnail_url)

    embed.add_field(
        name="Primeira faixa",
        value=_track_link(first_track.title, first_track.webpage_url),
        inline=False,
    )
    embed.add_field(
        name="Posicao inicial",
        value=str(queue_start) if queue_start is not None else "Tocando agora",
        inline=True,
    )
    return embed


def now_playing_embed(
    track: Track,
    stream: Stream | None = None,
    *,
    loop_enabled: bool = False,
    volume: float | None = None,
) -> discord.Embed:
    title = stream.title if stream else track.title
    url = (stream.webpage_url if stream else None) or track.webpage_url
    thumbnail_url = (stream.thumbnail_url if stream else None) or track.thumbnail_url
    duration = (stream.duration if stream else None) or track.duration

    embed = discord.Embed(
        description=f":dvd: | Tocando {_track_link(title, url)}",
        color=EMBED_MUSIC,
    )
    _apply_requested_footer(embed, track.requested_by)

    if thumbnail_url:
        embed.set_image(url=thumbnail_url)

    embed.add_field(name="Tempo", value=_format_duration(duration), inline=True)
    embed.add_field(name="Loop", value="Ativo" if loop_enabled else "Inativo", inline=True)

    if volume is not None:
        embed.add_field(name="Volume", value=f"{int(volume * 100)}%", inline=True)

    return embed


def _track_link(title: str, url: str | None) -> str:
    safe_title = discord.utils.escape_markdown(title)
    if url:
        return f"[{safe_title}]({url})"
    return f"**{safe_title}**"


def _apply_requested_footer(embed: discord.Embed, user: discord.abc.User) -> None:
    embed.set_footer(
        text=f"Solicitado por {user.display_name}",
        icon_url=user.display_avatar.url,
    )


def _format_duration(duration: int | None) -> str:
    if duration is None:
        return "Desconhecido"

    minutes, seconds = divmod(int(duration), 60)
    hours, minutes = divmod(minutes, 60)

    if hours:
        return f"{hours}:{minutes:02d}:{seconds:02d}"

    return f"{minutes}:{seconds:02d}"


# Utils embeds


def help_embed(prefix: str, *, slash: bool = False) -> discord.Embed:
    display_prefix = "/" if slash else prefix
    embed = discord.Embed(
        title="Ajuda da Nekonana",
        description=(
            "Estrutura: `prefixo` `comando` - funcao | aliases\n"
            f"Prefixo atual: `{display_prefix}`"
        ),
        color=discord.Color.blurple(),
    )

    sorted_commands = sorted(HELP_COMMANDS, key=lambda item: str(item["category"]))
    for category, commands in groupby(sorted_commands, key=lambda item: str(item["category"])):
        lines = [
            _format_help_command_line(command, display_prefix, slash=slash)
            for command in commands
        ]
        _add_help_category_fields(embed, category, lines)

    embed.set_footer(text="Comandos de prefixo aceitam maiusculas e minusculas.")
    return embed


def _format_help_command_line(
    command: dict[str, object],
    prefix: str,
    *,
    slash: bool,
) -> str:
    aliases = "-" if slash else _format_help_aliases(command)
    return (
        f"`{prefix}` `{_help_usage_for(command, slash=slash)}` - "
        f"{command['function']} | aliases: {aliases}"
    )


def _help_usage_for(command: dict[str, object], *, slash: bool) -> str:
    usage_key = "slash_usage" if slash else "prefix_usage"
    return str(command.get(usage_key) or command["command"])


def _format_help_aliases(command: dict[str, object]) -> str:
    aliases = command.get("aliases") or []
    if not aliases:
        return "-"

    return ", ".join(f"`{alias}`" for alias in aliases)


def _add_help_category_fields(
    embed: discord.Embed,
    category: str,
    lines: list[str],
    *,
    max_length: int = 950,
) -> None:
    chunk: list[str] = []
    chunk_length = 0
    chunk_index = 0

    for line in lines:
        separator_length = 1 if chunk else 0
        next_length = chunk_length + separator_length + len(line)
        if chunk and next_length > max_length:
            _add_help_chunk(embed, category, chunk, chunk_index)
            chunk = []
            chunk_length = 0
            chunk_index += 1

        chunk.append(line)
        chunk_length += (1 if chunk_length else 0) + len(line)

    if chunk:
        _add_help_chunk(embed, category, chunk, chunk_index)


def _add_help_chunk(
    embed: discord.Embed,
    category: str,
    lines: list[str],
    chunk_index: int,
) -> None:
    name = category if chunk_index == 0 else f"{category} (cont.)"
    embed.add_field(name=name, value="\n".join(lines), inline=False)
