# Nekonana

<p align="center">
  <img src="docs/preview.png" alt="Nekonana preview" width="720">
</p>

[![Python version](https://img.shields.io/badge/python-3.12-blue.svg)](https://python.org)[![discord.py](https://img.shields.io/badge/discord.py-2.7.1-5865F2.svg)](https://discordpy.readthedocs.io/)


[![yt-dlp](https://img.shields.io/badge/yt--dlp-2026.6.9-red.svg)](https://github.com/yt-dlp/yt-dlp)
[![Spotify](https://img.shields.io/badge/spotify-supported-1DB954.svg)](https://developer.spotify.com/)[![FFmpeg](https://img.shields.io/badge/ffmpeg-included-007808.svg)](https://ffmpeg.org/)

[![Package manager](https://img.shields.io/badge/package%20manager-uv-DE5FE9.svg)](https://docs.astral.sh/uv/)[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-261230.svg)](https://docs.astral.sh/ruff/)

## Descricao

Nekonana e um bot de musica para Discord feito em Python, com foco em comandos por prefixo, fila por servidor e suporte a links do YouTube e Spotify. O bot resolve musicas com `yt-dlp`, transmite audio pelo FFmpeg incluso no projeto e mantem uma estrutura modular para facilitar a criacao de novos comandos.

## Instalacao

### Windows

Execute:

```bat
install.bat
```

Depois preencha o arquivo `.env` criado a partir de `example.env`.


Configure no `.env`:

```env
DISCORD_TOKEN=your_token_aqui
GUILD_ID=your_server_id
COMMAND_PREFIX=!
SPOTIFY_CLIENT_ID=your_client_id_spotify
SPOTIFY_CLIENT_SECRET=your_client_secret_spotify
IDLE_DISCONNECT_SECONDS=180
MAX_PLAYLIST_ITEMS=25
```

`SPOTIFY_CLIENT_ID` e `SPOTIFY_CLIENT_SECRET` sao opcionais para iniciar o bot.

## Execucao

No Windows:

```bat
run_bot.bat
```

## Organizacao

```text
nekonana/
  commands/
    music/
    utils/
    fun/
    moderation/
  slash_commands/
examples/
  prefix_command.py
  slash_command.py
bin/
  ffmpeg.exe
```

Comandos de prefixo ficam em `commands/<categoria>/<comando>.py`. Arquivos dentro de `examples` servem apenas como molde e nao sao carregados automaticamente.

## 🙏 Suporte
<p align="left">
  <a href="https://ko-fi.com/souzax" target="_blank" rel="noopener noreferrer"><img src="https://img.shields.io/badge/Ko--fi-Donate-ff5e5b?style=flat-square&logo=ko-fi&logoColor=white" alt="Donate on Ko-fi"/></a>
</p>
