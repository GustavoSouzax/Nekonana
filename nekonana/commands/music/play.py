from __future__ import annotations

from discord.ext import commands

from nekonana.commands.music.helpers import author_voice_channel
from nekonana.embeds import added_playlist_embed, added_track_embed
from nekonana.player import MusicPlayerRegistry
from nekonana.resolver import ResolverError


def build_play_command(players: MusicPlayerRegistry) -> commands.Command:
    @commands.command(name="play", aliases=("p",))
    @commands.guild_only()
    async def play(ctx: commands.Context, *, query: str) -> None:
        voice_channel = author_voice_channel(ctx)
        if voice_channel is None:
            await ctx.reply("Entre em um canal de voz primeiro.", mention_author=False)
            return

        player = players.get(ctx.guild)

        async with ctx.typing():
            queue_position = _queue_position_for_next_track(player)

            try:
                tracks = await player.resolver.resolve_tracks(query, ctx.author)
            except ResolverError as exc:
                await ctx.reply(str(exc), mention_author=False)
                return

            player.bind_text_channel(ctx.channel)
            await player.connect(voice_channel)
            await player.enqueue(tracks)

        if len(tracks) == 1:
            await ctx.reply(
                embed=added_track_embed(tracks[0], queue_position),
                mention_author=False,
            )
            return

        await ctx.reply(
            embed=added_playlist_embed(tracks, queue_position),
            mention_author=False,
        )

    @play.error
    async def play_error(
        ctx: commands.Context,
        error: commands.CommandError,
    ) -> None:
        if isinstance(error, commands.MissingRequiredArgument):
            await ctx.reply(
                "Use: `!play <link do YouTube, link do Spotify ou busca>`",
                mention_author=False,
            )
            return

        raise error

    return play


def _queue_position_for_next_track(player: object) -> int | None:
    has_active_track = bool(
        player.current
        or player.is_playing
        or player.queue.qsize() > 0
    )

    if not has_active_track:
        return None

    return player.queue.qsize() + 1
