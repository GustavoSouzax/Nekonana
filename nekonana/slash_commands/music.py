from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from nekonana.embeds import added_playlist_embed, added_track_embed, now_playing_embed
from nekonana.models import Track
from nekonana.player import GuildMusicPlayer, MusicPlayerRegistry
from nekonana.resolver import ResolverError


def setup_music_slash_commands(
    bot: commands.Bot,
    players: MusicPlayerRegistry,
) -> None:
    @app_commands.command(name="play", description="Adiciona uma musica a fila.")
    @app_commands.describe(query="Link do YouTube, Spotify ou termo de busca.")
    @app_commands.guild_only()
    async def play(interaction: discord.Interaction, query: str) -> None:
        if interaction.guild is None:
            await interaction.response.send_message(
                "Este comando so funciona em servidores.",
                ephemeral=True,
            )
            return

        voice_channel = _interaction_voice_channel(interaction)
        if voice_channel is None:
            await interaction.response.send_message(
                "Entre em um canal de voz primeiro.",
                ephemeral=True,
            )
            return

        player = players.get(interaction.guild)
        await interaction.response.defer(thinking=True)

        queue_position = _queue_position_for_next_track(player)
        try:
            tracks = await player.resolver.resolve_tracks(query, interaction.user)
        except ResolverError as exc:
            await interaction.followup.send(str(exc))
            return

        if interaction.channel is not None:
            player.bind_text_channel(interaction.channel)

        await player.connect(voice_channel)
        await player.enqueue(tracks)

        embed = (
            added_track_embed(tracks[0], queue_position)
            if len(tracks) == 1
            else added_playlist_embed(tracks, queue_position)
        )
        await interaction.followup.send(embed=embed)

    @app_commands.command(name="pause", description="Pausa a musica atual.")
    @app_commands.guild_only()
    async def pause(interaction: discord.Interaction) -> None:
        player = _player_for(interaction, players)
        if player and player.pause():
            await interaction.response.send_message("Pausado.")
            return

        await interaction.response.send_message("Nao ha musica tocando agora.", ephemeral=True)

    @app_commands.command(name="resume", description="Retoma a musica pausada.")
    @app_commands.guild_only()
    async def resume(interaction: discord.Interaction) -> None:
        player = _player_for(interaction, players)
        if player and player.resume():
            await interaction.response.send_message("Retomando.")
            return

        await interaction.response.send_message("Nao ha musica pausada agora.", ephemeral=True)

    @app_commands.command(name="skip", description="Pula para a proxima faixa.")
    @app_commands.guild_only()
    async def skip(interaction: discord.Interaction) -> None:
        player = _player_for(interaction, players)
        if player and player.skip():
            await interaction.response.send_message("Pulando para a proxima faixa.")
            return

        await interaction.response.send_message("Nao ha faixa para pular.", ephemeral=True)

    @app_commands.command(name="loop", description="Ativa ou desativa o loop da faixa atual.")
    @app_commands.guild_only()
    async def loop(interaction: discord.Interaction) -> None:
        player = _player_for(interaction, players)
        if player is None:
            return

        enabled = player.toggle_loop()
        message = (
            "Loop da faixa atual ativado."
            if enabled
            else "Loop da faixa atual desativado."
        )
        await interaction.response.send_message(message)

    @app_commands.command(name="queue", description="Mostra a fila de musicas.")
    @app_commands.guild_only()
    async def queue(interaction: discord.Interaction) -> None:
        player = _player_for(interaction, players)
        if player is None:
            return

        await interaction.response.send_message(embed=_queue_embed(player))

    @app_commands.command(name="nowplaying", description="Mostra a musica tocando agora.")
    @app_commands.guild_only()
    async def nowplaying(interaction: discord.Interaction) -> None:
        player = _player_for(interaction, players)
        if player is None:
            return

        if player.current is None:
            await interaction.response.send_message(
                "Nao ha musica tocando agora.",
                ephemeral=True,
            )
            return

        await interaction.response.send_message(
            embed=now_playing_embed(
                player.current,
                player.current_stream,
                loop_enabled=player.loop_current,
                volume=player.volume,
            )
        )

    @app_commands.command(name="clear", description="Limpa a fila de musicas.")
    @app_commands.guild_only()
    async def clear(interaction: discord.Interaction) -> None:
        player = _player_for(interaction, players)
        if player is None:
            return

        removed = player.clear_queue()
        if removed == 0:
            await interaction.response.send_message("A fila ja esta vazia.", ephemeral=True)
            return

        await interaction.response.send_message(f"Removi **{removed}** faixa(s) da fila.")

    @app_commands.command(name="remove", description="Remove uma faixa da fila.")
    @app_commands.describe(position="Posicao da faixa na fila.")
    @app_commands.guild_only()
    async def remove(interaction: discord.Interaction, position: int) -> None:
        player = _player_for(interaction, players)
        if player is None:
            return

        removed = player.remove_from_queue(position)
        if removed is None:
            await interaction.response.send_message(
                "Informe uma posicao valida da fila.",
                ephemeral=True,
            )
            return

        await interaction.response.send_message(f"Removido da fila: **{removed.title}**")

    @app_commands.command(name="shuffle", description="Embaralha a fila de musicas.")
    @app_commands.guild_only()
    async def shuffle(interaction: discord.Interaction) -> None:
        player = _player_for(interaction, players)
        if player is None:
            return

        total = player.shuffle_queue()
        if total < 2:
            await interaction.response.send_message(
                "Preciso de pelo menos 2 faixas na fila.",
                ephemeral=True,
            )
            return

        await interaction.response.send_message(f"Fila embaralhada com **{total}** faixa(s).")

    @app_commands.command(name="stop", description="Para a musica e limpa a fila.")
    @app_commands.guild_only()
    async def stop(interaction: discord.Interaction) -> None:
        player = _player_for(interaction, players)
        if player is None:
            return

        stopped = player.stop_playback()
        message = (
            "Musica parada e fila limpa."
            if stopped
            else "Fila limpa. Nao havia musica tocando."
        )
        await interaction.response.send_message(message)

    @app_commands.command(name="leave", description="Desconecta o bot do canal de voz.")
    @app_commands.guild_only()
    async def leave(interaction: discord.Interaction) -> None:
        player = _player_for(interaction, players)
        if player is None:
            return

        await player.stop()
        await interaction.response.send_message("Desconectado do canal de voz.")

    @app_commands.command(name="volume", description="Mostra ou altera o volume.")
    @app_commands.describe(percent="Volume entre 0 e 200.")
    @app_commands.guild_only()
    async def volume(
        interaction: discord.Interaction,
        percent: app_commands.Range[int, 0, 200] | None = None,
    ) -> None:
        player = _player_for(interaction, players)
        if player is None:
            return

        if percent is None:
            await interaction.response.send_message(
                f"Volume atual: **{int(player.volume * 100)}%**"
            )
            return

        new_volume = player.set_volume(percent / 100)
        await interaction.response.send_message(
            f"Volume definido para **{int(new_volume * 100)}%**."
        )

    for command in (
        play,
        pause,
        resume,
        skip,
        loop,
        queue,
        nowplaying,
        clear,
        remove,
        shuffle,
        stop,
        leave,
        volume,
    ):
        bot.tree.add_command(command)


def _interaction_voice_channel(
    interaction: discord.Interaction,
) -> discord.VoiceChannel | None:
    user = interaction.user
    if not isinstance(user, discord.Member):
        return None

    voice = user.voice
    if voice and isinstance(voice.channel, discord.VoiceChannel):
        return voice.channel

    return None


def _player_for(
    interaction: discord.Interaction,
    players: MusicPlayerRegistry,
) -> GuildMusicPlayer | None:
    if interaction.guild is None:
        return None

    return players.get(interaction.guild)


def _queue_position_for_next_track(player: GuildMusicPlayer) -> int | None:
    has_active_track = bool(
        player.current
        or player.is_playing
        or player.queue.qsize() > 0
    )

    if not has_active_track:
        return None

    return player.queue.qsize() + 1


def _queue_embed(player: GuildMusicPlayer) -> discord.Embed:
    tracks = player.queue_snapshot()
    embed = discord.Embed(title="Fila de musica", color=discord.Color.blurple())

    if player.current:
        embed.add_field(
            name="Tocando agora",
            value=f"**{player.current.title}**",
            inline=False,
        )

    if not tracks:
        embed.add_field(name="Proximas faixas", value="A fila esta vazia.", inline=False)
    else:
        lines = [
            f"`{index}.` {_track_link(track)}"
            for index, track in enumerate(tracks[:10], start=1)
        ]
        if len(tracks) > 10:
            lines.append(f"... e mais {len(tracks) - 10} faixa(s).")

        embed.add_field(name="Proximas faixas", value="\n".join(lines), inline=False)

    embed.set_footer(text=f"Loop: {'ativo' if player.loop_current else 'inativo'}")
    return embed


def _track_link(track: Track) -> str:
    if track.webpage_url:
        return f"[{track.title}]({track.webpage_url})"
    return f"**{track.title}**"
