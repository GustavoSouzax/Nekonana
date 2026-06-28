from __future__ import annotations

import discord
from discord.ext import commands


def build_help_command() -> commands.Command:
    @commands.command(name="help", aliases=("ajuda", "commands", "comandos"))
    async def help_command(ctx: commands.Context) -> None:
        prefix = _prefix_for(ctx)
        embed = discord.Embed(
            title="Ajuda da Nekonana",
            description=f"Prefixo atual: `{prefix}`",
            color=discord.Color.blurple(),
        )
        embed.add_field(
            name="Musica",
            value="\n".join(
                [
                    f"`{prefix}play <link ou busca>` adiciona musica",
                    f"`{prefix}pause` pausa",
                    f"`{prefix}resume` retoma",
                    f"`{prefix}skip` pula",
                    f"`{prefix}stop` para e limpa a fila",
                    f"`{prefix}leave` sai do canal de voz",
                    f"`{prefix}loop` ativa/desativa repeticao da faixa",
                    f"`{prefix}queue` mostra a fila",
                    f"`{prefix}nowplaying` mostra a musica atual",
                    f"`{prefix}remove <posicao>` remove uma faixa",
                    f"`{prefix}clear` limpa a fila",
                    f"`{prefix}shuffle` embaralha a fila",
                    f"`{prefix}volume <0-200>` ajusta o volume",
                ]
            ),
            inline=False,
        )
        embed.add_field(
            name="Diversao",
            value=f"`{prefix}ping` mostra latencia e informacoes do bot",
            inline=False,
        )
        embed.set_footer(text="Comandos aceitam maiusculas e minusculas.")

        await ctx.reply(embed=embed, mention_author=False)

    return help_command


def _prefix_for(ctx: commands.Context) -> str:
    prefix = ctx.clean_prefix
    if prefix.endswith(" "):
        return prefix.strip()
    return prefix
