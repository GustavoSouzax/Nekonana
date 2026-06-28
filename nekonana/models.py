from __future__ import annotations

from dataclasses import dataclass

import discord


@dataclass(frozen=True, slots=True)
class Track:
    title: str
    query: str
    webpage_url: str | None
    requested_by: discord.abc.User
    duration: int | None = None
    thumbnail_url: str | None = None


@dataclass(frozen=True, slots=True)
class Stream:
    title: str
    stream_url: str
    webpage_url: str | None
    duration: int | None = None
    thumbnail_url: str | None = None
