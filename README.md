# Zoe Music MCP

MCP server that exposes the [Zoe Music Control](https://github.com/markmolina/zoe-music-control) REST API as tools for AI assistants.

## Tools

| Tool | Description |
|------|-------------|
| `get_now_playing` | Current track, artist, album, progress |
| `play_music` | Play a URI or resume playback |
| `pause_music` | Pause playback |
| `skip_track` | Next track |
| `previous_track` | Previous track |
| `set_volume` | Set speaker group volume (0-100) |
| `list_speakers` | List speaker groups and status |
| `activate_speakers` | Activate a speaker group |
| `deactivate_speakers` | Stop and deactivate a group |
| `get_queue` | Current playback queue |
| `add_to_queue` | Add track to queue |
| `clear_queue` | Clear queue and stop |
| `search_music` | Search tracks by name/artist/album |
| `get_playlists` | User's Spotify playlists |
| `get_playlist_tracks` | Tracks in a playlist |
| `get_recently_played` | Recently played tracks |
| `get_status` | System health check |

## Setup

```bash
pip install --index-url https://pypi.org/simple/ -e .
```

## Usage

### Claude Code

```bash
claude mcp add zoe-music -- python /path/to/zoe-music-mcp/server.py
```

Or in `~/.claude/settings.json`:

```json
{
  "mcpServers": {
    "zoe-music": {
      "command": "python",
      "args": ["/path/to/zoe-music-mcp/server.py"],
      "env": {
        "ZOE_MUSIC_URL": "https://audio.markmolina.nl:8443"
      }
    }
  }
}
```

### Environment

| Variable | Default | Description |
|----------|---------|-------------|
| `ZOE_MUSIC_URL` | `https://audio.markmolina.nl:8443` | Base URL of the Zoe Music Control API |

## Architecture

```
AI Assistant (Claude, Zoe, etc.)
    |
    | stdio (MCP protocol)
    |
    v
zoe-music-mcp (this server)
    |
    | HTTPS
    |
    v
Zoe Music Control API (Pi @ audio.markmolina.nl:8443)
    |
    v
Music Assistant -> AirPlay 2 Speakers
```
