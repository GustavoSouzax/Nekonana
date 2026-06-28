from __future__ import annotations

import asyncio
import random
from collections import deque
from contextlib import suppress

import discord
from discord.ext import commands

from .config import Settings
from .embeds import now_playing_embed
from .models import Stream, Track
from .resolver import MusicResolver, ResolverError


FFMPEG_BEFORE_OPTIONS = (
    "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5"
)
FFMPEG_OPTIONS = "-vn"


class GuildMusicPlayer:
    def __init__(
        self,
        bot: commands.Bot,
        guild: discord.Guild,
        resolver: MusicResolver,
        settings: Settings,
    ) -> None:
        self.bot = bot
        self.guild = guild
        self.resolver = resolver
        self.settings = settings
        self.queue: asyncio.Queue[Track] = asyncio.Queue()
        self.current: Track | None = None
        self.current_stream: Stream | None = None
        self.voice_client: discord.VoiceClient | None = None
        self.text_channel: discord.abc.Messageable | None = None
        self.loop_current = False
        self.volume = 0.75
        self._skip_requested = False
        self._worker_task: asyncio.Task[None] | None = None

    @property
    def is_playing(self) -> bool:
        return bool(self.voice_client and self.voice_client.is_playing())

    async def connect(self, channel: discord.VoiceChannel) -> None:
        if self.voice_client and self.voice_client.is_connected():
            if self.voice_client.channel != channel:
                await self.voice_client.move_to(channel)
            return

        self.voice_client = await channel.connect(self_deaf=True)

    def bind_text_channel(self, channel: discord.abc.Messageable) -> None:
        self.text_channel = channel

    async def enqueue(self, tracks: list[Track]) -> None:
        for track in tracks:
            await self.queue.put(track)

        self._ensure_worker()

    def pause(self) -> bool:
        if self.voice_client and self.voice_client.is_playing():
            self.voice_client.pause()
            return True
        return False

    def resume(self) -> bool:
        if self.voice_client and self.voice_client.is_paused():
            self.voice_client.resume()
            return True
        return False

    def skip(self) -> bool:
        if self.voice_client and (
            self.voice_client.is_playing() or self.voice_client.is_paused()
        ):
            self._skip_requested = True
            self.voice_client.stop()
            return True
        return False

    def toggle_loop(self) -> bool:
        self.loop_current = not self.loop_current
        return self.loop_current

    def queue_snapshot(self) -> list[Track]:
        return list(self.queue._queue)

    def clear_queue(self) -> int:
        removed = 0
        while not self.queue.empty():
            self.queue.get_nowait()
            self.queue.task_done()
            removed += 1

        return removed

    def remove_from_queue(self, position: int) -> Track | None:
        if position < 1 or position > self.queue.qsize():
            return None

        queued_tracks = self.queue_snapshot()
        removed = queued_tracks.pop(position - 1)
        self.queue._queue = deque(queued_tracks)
        self.queue.task_done()
        return removed

    def shuffle_queue(self) -> int:
        queued_tracks = self.queue_snapshot()
        random.shuffle(queued_tracks)
        self.queue._queue = deque(queued_tracks)
        return len(queued_tracks)

    def set_volume(self, volume: float) -> float:
        self.volume = max(0.0, min(volume, 2.0))

        if self.voice_client and self.voice_client.source:
            source = self.voice_client.source
            if isinstance(source, discord.PCMVolumeTransformer):
                source.volume = self.volume

        return self.volume

    def stop_playback(self) -> bool:
        self.loop_current = False
        self.clear_queue()
        return self.skip()

    async def stop(self) -> None:
        self.loop_current = False
        self.clear_queue()

        current_task = asyncio.current_task()
        if self._worker_task and self._worker_task is not current_task:
            self._worker_task.cancel()
            with suppress(asyncio.CancelledError):
                await self._worker_task

        if self.voice_client and self.voice_client.is_connected():
            await self.voice_client.disconnect(force=True)

        self.voice_client = None
        self.current = None
        self.current_stream = None

    def _ensure_worker(self) -> None:
        if self._worker_task is None or self._worker_task.done():
            self._worker_task = asyncio.create_task(
                self._worker(),
                name=f"music-player-{self.guild.id}",
            )

    async def _worker(self) -> None:
        while True:
            try:
                track = await asyncio.wait_for(
                    self.queue.get(),
                    timeout=self.settings.idle_disconnect_seconds,
                )
            except TimeoutError:
                await self.stop()
                return

            self.current = track
            self.current_stream = None

            repeat_track = True
            while repeat_track:
                try:
                    await self._play(track)
                except ResolverError as exc:
                    await self._send_to_music_channel(
                        f"Nao consegui tocar **{track.title}**: {exc}"
                    )
                    repeat_track = False
                except Exception as exc:
                    await self._send_to_music_channel(
                        f"Erro inesperado ao tocar **{track.title}**: `{exc}`"
                    )
                    repeat_track = False
                else:
                    repeat_track = (
                        self.loop_current
                        and not self._skip_requested
                        and self.voice_client is not None
                        and self.voice_client.is_connected()
                    )
                finally:
                    self._skip_requested = False

            self.current = None
            self.current_stream = None
            self.queue.task_done()

    async def _play(self, track: Track) -> None:
        if not self.voice_client or not self.voice_client.is_connected():
            raise ResolverError("Nao estou conectado a um canal de voz.")

        stream = await self.resolver.resolve_stream(track)
        self.current_stream = stream
        audio = discord.FFmpegPCMAudio(
            stream.stream_url,
            executable=self.settings.ffmpeg_executable,
            before_options=FFMPEG_BEFORE_OPTIONS,
            options=FFMPEG_OPTIONS,
        )
        source = discord.PCMVolumeTransformer(audio, volume=self.volume)

        finished = asyncio.Event()

        def after_playback(error: Exception | None) -> None:
            if error:
                self.bot.loop.call_soon_threadsafe(
                    asyncio.create_task,
                    self._send_to_music_channel(f"Falha no player: `{error}`"),
                )
            self.bot.loop.call_soon_threadsafe(finished.set)

        self.voice_client.play(source, after=after_playback)
        await self._send_to_music_channel(
            embed=now_playing_embed(
                track,
                stream,
                loop_enabled=self.loop_current,
                volume=self.volume,
            )
        )
        await finished.wait()

    async def _send_to_music_channel(
        self,
        content: str | None = None,
        *,
        embed: discord.Embed | None = None,
    ) -> None:
        if self.text_channel is not None:
            await self.text_channel.send(content=content, embed=embed)


class MusicPlayerRegistry:
    def __init__(
        self,
        bot: commands.Bot,
        resolver: MusicResolver,
        settings: Settings,
    ) -> None:
        self.bot = bot
        self.resolver = resolver
        self.settings = settings
        self._players: dict[int, GuildMusicPlayer] = {}

    def get(self, guild: discord.Guild) -> GuildMusicPlayer:
        player = self._players.get(guild.id)
        if player is None:
            player = GuildMusicPlayer(self.bot, guild, self.resolver, self.settings)
            self._players[guild.id] = player
        return player

    async def close_all(self) -> None:
        await asyncio.gather(
            *(player.stop() for player in self._players.values()),
            return_exceptions=True,
        )
