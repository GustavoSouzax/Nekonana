from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent.parent
BUNDLED_FFMPEG = PROJECT_ROOT / "bin" / "ffmpeg.exe"


@dataclass(frozen=True, slots=True)
class Settings:
    discord_token: str
    command_prefix: str = "!"
    guild_id: int | None = None
    spotify_client_id: str | None = None
    spotify_client_secret: str | None = None
    ffmpeg_executable: str = str(BUNDLED_FFMPEG)
    idle_disconnect_seconds: int = 180
    max_playlist_items: int = 25

    @property
    def spotify_enabled(self) -> bool:
        return bool(self.spotify_client_id and self.spotify_client_secret)


def _get_int(name: str, default: int) -> int:
    raw_value = os.getenv(name)
    if raw_value is None:
        return default

    try:
        value = int(raw_value)
    except ValueError as exc:
        raise RuntimeError(f"{name} precisa ser um numero inteiro.") from exc

    if value < 1:
        raise RuntimeError(f"{name} precisa ser maior que zero.")

    return value


def load_settings() -> Settings:
    load_dotenv()

    token = os.getenv("DISCORD_TOKEN")
    if not token:
        raise RuntimeError("DISCORD_TOKEN nao foi configurado.")

    return Settings(
        discord_token=token,
        command_prefix=os.getenv("COMMAND_PREFIX", "!"),
        guild_id=_get_optional_int("GUILD_ID"),
        spotify_client_id=os.getenv("SPOTIFY_CLIENT_ID"),
        spotify_client_secret=os.getenv("SPOTIFY_CLIENT_SECRET"),
        idle_disconnect_seconds=_get_int("IDLE_DISCONNECT_SECONDS", 180),
        max_playlist_items=_get_int("MAX_PLAYLIST_ITEMS", 25),
    )


def _get_optional_int(name: str) -> int | None:
    raw_value = os.getenv(name)
    if raw_value in (None, "", "id_do_servidor_aqui"):
        return None

    try:
        return int(raw_value)
    except ValueError as exc:
        raise RuntimeError(f"{name} precisa ser um numero inteiro.") from exc
