"""MCP server for Zoe Music Control.

Exposes the Zoe Music Control REST API as MCP tools so AI assistants
can control music playback, speakers, and browsing.
"""

import os

import httpx
from mcp.server.fastmcp import FastMCP

BASE_URL = os.environ.get("ZOE_MUSIC_URL", "https://audio.markmolina.nl:8443")

mcp = FastMCP(
    "Zoe Music Control",
    instructions=(
        "Control music playback, speakers, and browsing on the home audio system. "
        "Music plays through AirPlay 2 speakers (HomePod, Audio Pro C20 stereo pairs). "
        "Use search or playlists to find music, then play it. "
        "Speaker groups can be activated/deactivated independently."
    ),
)


def _client() -> httpx.AsyncClient:
    return httpx.AsyncClient(base_url=BASE_URL, verify=False, timeout=10.0)


# --- Playback ---


@mcp.tool()
async def get_now_playing() -> dict:
    """Get the currently playing track, artist, album, progress, and playback state."""
    async with _client() as client:
        r = await client.get("/api/v1/playback/now-playing")
        r.raise_for_status()
        return r.json()


@mcp.tool()
async def play_music(uri: str = "", group: str | None = None) -> dict:
    """Play a track or resume playback.

    Args:
        uri: Spotify/MA URI to play (e.g. from search results). Leave empty to resume.
        group: Speaker group ID to play on. Omit to use the currently active speaker.
    """
    body = {}
    if uri:
        body["uri"] = uri
    if group:
        body["group"] = group
    async with _client() as client:
        r = await client.post("/api/v1/playback/play", json=body)
        r.raise_for_status()
        return r.json()


@mcp.tool()
async def pause_music() -> dict:
    """Pause the currently playing music."""
    async with _client() as client:
        r = await client.post("/api/v1/playback/pause")
        r.raise_for_status()
        return r.json()


@mcp.tool()
async def skip_track() -> dict:
    """Skip to the next track."""
    async with _client() as client:
        r = await client.post("/api/v1/playback/skip")
        r.raise_for_status()
        return r.json()


@mcp.tool()
async def previous_track() -> dict:
    """Go back to the previous track."""
    async with _client() as client:
        r = await client.post("/api/v1/playback/previous")
        r.raise_for_status()
        return r.json()


# --- Volume ---


@mcp.tool()
async def set_volume(group: str, level: int) -> dict:
    """Set the volume for a speaker group.

    Args:
        group: Speaker group ID (get from list_speakers).
        level: Volume level from 0 to 100.
    """
    async with _client() as client:
        r = await client.post("/api/v1/volume", json={"group": group, "level": level})
        r.raise_for_status()
        return r.json()


# --- Speakers ---


@mcp.tool()
async def list_speakers() -> dict:
    """List all speaker groups with their status, volume, and individual speakers."""
    async with _client() as client:
        r = await client.get("/api/v1/speakers")
        r.raise_for_status()
        return r.json()


@mcp.tool()
async def activate_speakers(group_id: str) -> dict:
    """Activate a speaker group so it joins playback.

    Args:
        group_id: The speaker group ID, or "all" to activate everything.
    """
    async with _client() as client:
        r = await client.post(f"/api/v1/speakers/group/{group_id}/activate")
        r.raise_for_status()
        return r.json()


@mcp.tool()
async def deactivate_speakers(group_id: str) -> dict:
    """Deactivate a speaker group (stops playback on those speakers).

    Args:
        group_id: The speaker group ID, or "all" to deactivate everything.
    """
    async with _client() as client:
        r = await client.post(f"/api/v1/speakers/group/{group_id}/deactivate")
        r.raise_for_status()
        return r.json()


# --- Queue ---


@mcp.tool()
async def get_queue() -> list:
    """Get the current playback queue."""
    async with _client() as client:
        r = await client.get("/api/v1/queue")
        r.raise_for_status()
        return r.json()


@mcp.tool()
async def add_to_queue(uri: str) -> dict:
    """Add a track to the playback queue.

    Args:
        uri: The track URI to add (from search or playlist results).
    """
    async with _client() as client:
        r = await client.post("/api/v1/queue/add", json={"uri": uri})
        r.raise_for_status()
        return r.json()


@mcp.tool()
async def clear_queue() -> dict:
    """Clear the playback queue and stop playback."""
    async with _client() as client:
        r = await client.delete("/api/v1/queue/clear")
        r.raise_for_status()
        return r.json()


# --- Browse ---


@mcp.tool()
async def search_music(query: str) -> list:
    """Search for tracks by name, artist, or album.

    Args:
        query: Search query (e.g. "Bohemian Rhapsody", "Daft Punk", "Abbey Road").
    """
    async with _client() as client:
        r = await client.get("/api/v1/browse/search", params={"q": query})
        r.raise_for_status()
        return r.json()


@mcp.tool()
async def get_playlists() -> list:
    """Get the user's Spotify playlists."""
    async with _client() as client:
        r = await client.get("/api/v1/browse/playlists")
        r.raise_for_status()
        return r.json()


@mcp.tool()
async def get_playlist_tracks(playlist_id: str) -> list:
    """Get tracks from a specific playlist.

    Args:
        playlist_id: Playlist ID in "provider://item_id" format (from get_playlists).
    """
    async with _client() as client:
        r = await client.get(f"/api/v1/browse/playlist/{playlist_id}")
        r.raise_for_status()
        return r.json()


@mcp.tool()
async def get_recently_played() -> list:
    """Get recently played tracks."""
    async with _client() as client:
        r = await client.get("/api/v1/browse/recently-played")
        r.raise_for_status()
        return r.json()


# --- Status ---


@mcp.tool()
async def get_status() -> dict:
    """Get system health: Music Assistant connection, discovered speakers, active groups."""
    async with _client() as client:
        r = await client.get("/api/v1/status")
        r.raise_for_status()
        return r.json()


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
