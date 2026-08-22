from __future__ import annotations

import asyncio
import re
from collections.abc import Iterable
from typing import Any

import discord
import spotipy
from spotipy.exceptions import SpotifyException
from spotipy.oauth2 import SpotifyClientCredentials
from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError

from .config import Settings
from .models import Stream, Track


SPOTIFY_URL_RE = re.compile(
    r"https?://open\.spotify\.com/(?:intl-[a-z]{2}/)?"
    r"(?P<kind>track|album|playlist|artist)/(?P<id>[A-Za-z0-9]+)",
    re.IGNORECASE,
)
SPOTIFY_MARKET = "BR"
YOUTUBE_STREAM_EXTRACTOR_ARGS = {
    "youtube": {
        "player_client": ["android"],
    },
}


class ResolverError(RuntimeError):
    pass


class MusicResolver:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._spotify: spotipy.Spotify | None = None

        if settings.spotify_enabled:
            auth_manager = SpotifyClientCredentials(
                client_id=settings.spotify_client_id,
                client_secret=settings.spotify_client_secret,
            )
            self._spotify = spotipy.Spotify(auth_manager=auth_manager)

    async def resolve_tracks(
        self,
        query: str,
        requested_by: discord.abc.User,
    ) -> list[Track]:
        query = query.strip()
        if not query:
            raise ResolverError("Informe um link ou termo de busca.")

        spotify_match = SPOTIFY_URL_RE.search(query)
        if spotify_match:
            try:
                return await self._resolve_spotify(spotify_match, requested_by)
            except SpotifyException as exc:
                raise ResolverError(
                    "Nao consegui consultar o Spotify. Verifique o link ou tente novamente."
                ) from exc

        return await self._resolve_youtube(query, requested_by)

    async def resolve_stream(self, track: Track) -> Stream:
        data = await self._extract(
            track.query,
            {
                "format": "bestaudio/best",
                "noplaylist": True,
                "quiet": True,
                "no_warnings": True,
                "extractor_args": YOUTUBE_STREAM_EXTRACTOR_ARGS,
            },
        )
        if data is None:
            raise ResolverError("Nao encontrei audio para esta faixa.")

        if "entries" in data:
            entries = [entry for entry in data["entries"] or [] if entry]
            if not entries:
                raise ResolverError("Nao encontrei audio para esta faixa.")
            data = entries[0]

        stream_url = data.get("url")
        if not stream_url:
            raise ResolverError("Nao foi possivel obter o stream de audio.")

        return Stream(
            title=data.get("title") or track.title,
            stream_url=stream_url,
            webpage_url=data.get("webpage_url") or track.webpage_url,
            duration=data.get("duration") or track.duration,
            thumbnail_url=data.get("thumbnail") or track.thumbnail_url,
        )

    async def _resolve_youtube(
        self,
        query: str,
        requested_by: discord.abc.User,
    ) -> list[Track]:
        lookup = query if _looks_like_url(query) else f"ytsearch1:{query}"
        data = await self._extract(
            lookup,
            {
                "extract_flat": "in_playlist",
                "ignoreerrors": True,
                "quiet": True,
                "no_warnings": True,
                "playlistend": self.settings.max_playlist_items,
            },
        )
        if data is None:
            raise ResolverError(
                "Nao consegui processar esse link. Verifique se e um link "
                "valido do YouTube ou Spotify."
            )

        entries = data.get("entries")
        if entries:
            tracks = [
                self._track_from_ytdlp_entry(entry, requested_by)
                for entry in entries
                if entry
            ]
        else:
            tracks = [self._track_from_ytdlp_entry(data, requested_by)]

        if not tracks:
            raise ResolverError("Nao encontrei resultados para tocar.")

        return tracks[: self.settings.max_playlist_items]

    async def _resolve_spotify(
        self,
        match: re.Match[str],
        requested_by: discord.abc.User,
    ) -> list[Track]:
        if self._spotify is None:
            raise ResolverError(
                "Links do Spotify precisam de SPOTIFY_CLIENT_ID e "
                "SPOTIFY_CLIENT_SECRET."
            )

        kind = match.group("kind")
        spotify_id = match.group("id")

        if kind == "artist":
            artist = await asyncio.to_thread(self._spotify.artist, spotify_id)
            artist_name = artist.get("name")
            if not artist_name:
                raise ResolverError("Nao consegui identificar esse artista no Spotify.")

            top_tracks = await asyncio.to_thread(
                self._spotify.search,
                q=f'artist:"{artist_name}"',
                type="track",
                market=SPOTIFY_MARKET,
                limit=min(self.settings.max_playlist_items, 10),
            )
            tracks = [
                self._track_from_spotify(item, requested_by)
                for item in (top_tracks.get("tracks") or {}).get("items", [])
            ]

            if not tracks:
                raise ResolverError("Nao encontrei musicas desse artista no Spotify.")

            return tracks

        if kind == "track":
            track = await asyncio.to_thread(
                self._spotify.track,
                spotify_id,
                market=SPOTIFY_MARKET,
            )
            return [self._track_from_spotify(track, requested_by)]

        if kind == "album":
            album = await asyncio.to_thread(
                self._spotify.album,
                spotify_id,
                market=SPOTIFY_MARKET,
            )
            return [
                self._track_from_spotify(
                    item,
                    requested_by,
                    album_artist=album["artists"][0]["name"],
                )
                for item in album["tracks"]["items"][: self.settings.max_playlist_items]
            ]

        playlist_items = await asyncio.to_thread(
            self._spotify.playlist_items,
            spotify_id,
            additional_types=("track",),
            limit=self.settings.max_playlist_items,
            market=SPOTIFY_MARKET,
        )
        return [
            self._track_from_spotify(item["track"], requested_by)
            for item in playlist_items["items"]
            if item.get("track")
        ]

    async def _extract(self, query: str, options: dict[str, Any]) -> dict[str, Any] | None:
        def extract() -> dict[str, Any] | None:
            with YoutubeDL(options) as ytdl:
                return ytdl.extract_info(query, download=False)

        try:
            return await asyncio.to_thread(extract)
        except DownloadError as exc:
            raise ResolverError("Nao consegui processar esse link ou busca.") from exc

    def _track_from_ytdlp_entry(
        self,
        entry: dict[str, Any],
        requested_by: discord.abc.User,
    ) -> Track:
        title = entry.get("title") or "Faixa sem titulo"
        webpage_url = entry.get("webpage_url") or entry.get("url")
        query = _normalise_youtube_query(entry, fallback=webpage_url or title)

        return Track(
            title=title,
            query=query,
            webpage_url=webpage_url if _looks_like_url(webpage_url or "") else None,
            requested_by=requested_by,
            duration=entry.get("duration"),
            thumbnail_url=_thumbnail_from_entry(entry),
        )

    def _track_from_spotify(
        self,
        item: dict[str, Any],
        requested_by: discord.abc.User,
        album_artist: str | None = None,
    ) -> Track:
        artists = _artist_names(item.get("artists") or [])
        artist_text = ", ".join(artists) or album_artist or "Unknown artist"
        title = item.get("name") or "Spotify track"
        query = f"ytsearch1:{artist_text} - {title} audio"
        external_url = (item.get("external_urls") or {}).get("spotify")
        album = item.get("album") or {}

        return Track(
            title=f"{artist_text} - {title}",
            query=query,
            webpage_url=external_url,
            requested_by=requested_by,
            duration=_spotify_duration(item),
            thumbnail_url=_spotify_thumbnail(album),
        )


def _artist_names(artists: Iterable[dict[str, Any]]) -> list[str]:
    return [artist["name"] for artist in artists if artist.get("name")]


def _looks_like_url(value: str) -> bool:
    return value.startswith(("http://", "https://"))


def _normalise_youtube_query(entry: dict[str, Any], fallback: str) -> str:
    webpage_url = entry.get("webpage_url")
    if webpage_url:
        return webpage_url

    url = entry.get("url")
    if _looks_like_url(url or ""):
        return url

    video_id = entry.get("id") or url
    if video_id:
        return f"https://www.youtube.com/watch?v={video_id}"

    return fallback


def _thumbnail_from_entry(entry: dict[str, Any]) -> str | None:
    thumbnail = entry.get("thumbnail")
    if thumbnail:
        return thumbnail

    thumbnails = entry.get("thumbnails") or []
    if thumbnails:
        return thumbnails[-1].get("url")

    return None


def _spotify_duration(item: dict[str, Any]) -> int | None:
    duration_ms = item.get("duration_ms")
    if duration_ms is None:
        return None
    return int(duration_ms / 1000)


def _spotify_thumbnail(album: dict[str, Any]) -> str | None:
    images = album.get("images") or []
    if images:
        return images[0].get("url")
    return None
