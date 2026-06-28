from __future__ import annotations

from discord.ext import commands

from nekonana.player import MusicPlayerRegistry


def build_volume_command(players: MusicPlayerRegistry) -> commands.Command:
    @commands.command(name="volume", aliases=("vol",))
    @commands.guild_only()
    async def volume(ctx: commands.Context, percent: int | None = None) -> None:
        player = players.get(ctx.guild)

        if percent is None:
            await ctx.reply(
                f"Volume atual: **{int(player.volume * 100)}%**",
                mention_author=False,
            )
            return

        if percent < 0 or percent > 200:
            await ctx.reply("Use um volume entre 0 e 200.", mention_author=False)
            return

        new_volume = player.set_volume(percent / 100)
        await ctx.reply(
            f"Volume definido para **{int(new_volume * 100)}%**.",
            mention_author=False,
        )

    @volume.error
    async def volume_error(
        ctx: commands.Context,
        error: commands.CommandError,
    ) -> None:
        if isinstance(error, commands.BadArgument):
            await ctx.reply("Use: `!volume <0-200>`", mention_author=False)
            return

        raise error

    return volume
