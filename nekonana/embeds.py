from __future__ import annotations

import discord

from .models import Stream, Track


EMBED_MUSIC = 0xFF1F2D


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
