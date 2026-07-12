from __future__ import annotations


HELP_COMMANDS = [
    {
        "category": "Musica",
        "command": "play",
        "prefix_usage": "play <link ou busca>",
        "slash_usage": "play <query>",
        "function": "Adiciona uma musica do YouTube ou Spotify.",
        "aliases": ["p"],
    },
    {
        "category": "Musica",
        "command": "pause",
        "function": "Pausa a musica atual.",
        "aliases": [],
    },
    {
        "category": "Musica",
        "command": "resume",
        "function": "Retoma a musica pausada.",
        "aliases": [],
    },
    {
        "category": "Musica",
        "command": "skip",
        "function": "Pula para a proxima faixa.",
        "aliases": ["s"],
    },
    {
        "category": "Musica",
        "command": "loop",
        "function": "Ativa ou desativa a repeticao da faixa atual.",
        "aliases": ["repeat", "l"],
    },
    {
        "category": "Musica",
        "command": "queue",
        "function": "Mostra a fila de musicas.",
        "aliases": ["q", "fila"],
    },
    {
        "category": "Musica",
        "command": "nowplaying",
        "function": "Mostra a musica tocando agora.",
        "aliases": ["np", "tocando"],
    },
    {
        "category": "Musica",
        "command": "clear",
        "function": "Limpa a fila de musicas.",
        "aliases": ["clearqueue", "limpar"],
    },
    {
        "category": "Musica",
        "command": "remove",
        "prefix_usage": "remove <posicao>",
        "slash_usage": "remove <position>",
        "function": "Remove uma faixa da fila.",
        "aliases": ["rm", "remover"],
    },
    {
        "category": "Musica",
        "command": "shuffle",
        "function": "Embaralha a fila de musicas.",
        "aliases": ["embaralhar"],
    },
    {
        "category": "Musica",
        "command": "stop",
        "function": "Para a musica e limpa a fila.",
        "aliases": ["parar"],
    },
    {
        "category": "Musica",
        "command": "leave",
        "function": "Desconecta o bot do canal de voz.",
        "aliases": ["disconnect", "sair"],
    },
    {
        "category": "Musica",
        "command": "volume",
        "prefix_usage": "volume [0-200]",
        "slash_usage": "volume [percent]",
        "function": "Mostra ou altera o volume.",
        "aliases": ["vol"],
    },
    {
        "category": "Utilidades",
        "command": "help",
        "function": "Mostra a lista de comandos.",
        "aliases": ["ajuda", "commands", "comandos"],
    },
    {
        "category": "Utilidades",
        "command": "ping",
        "function": "Mostra latencia e informacoes do bot.",
        "aliases": ["latency"],
    },
]
