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
        "Music plays through AirPlay 2 speakers (HomePod, Audio Pro C20 stereo pairs) "
        "organized into zones. Use search or playlists to find music, then play it. "
        "Select a zone first, then control playback and volume within that zone."
    ),
)


def _client() -> httpx.AsyncClient:
    return httpx.AsyncClient(base_url=BASE_URL, verify=False, timeout=10.0)


# --- Playback ---


@mcp.tool()
async def get_now_playing() -> dict:
    """Get the currently playing track, artist, album, progress, playback state, and which zone is playing."""
    async with _client() as client:
        r = await client.get("/api/v1/playback/now-playing")
        r.raise_for_status()
        return r.json()


@mcp.tool()
async def play_music(
    uri: str = "",
    uris: list[str] | None = None,
    zone_id: str | None = None,
) -> dict:
    """Play a track, multiple tracks, or resume playback.

    Args:
        uri: Single Spotify/MA URI to play (e.g. from search results). Leave empty to resume.
        uris: List of URIs to play multiple tracks at once. Takes precedence over uri.
        zone_id: Zone ID to play on. Omit to use the currently selected zone.
    """
    body = {}
    if uris:
        body["uris"] = uris
    elif uri:
        body["uri"] = uri
    if zone_id:
        body["zone_id"] = zone_id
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
async def set_speaker_volume(speaker_name: str, level: int) -> dict:
    """Set the volume for an individual speaker (or stereo pair).

    Args:
        speaker_name: Logical speaker name (get from get_zone_speakers).
        level: Volume level from 0 to 100.
    """
    async with _client() as client:
        r = await client.post(
            "/api/v1/volume/speaker",
            json={"speaker_name": speaker_name, "level": level},
        )
        r.raise_for_status()
        return r.json()


@mcp.tool()
async def set_master_volume(zone_id: str, level: int) -> dict:
    """Set the master volume for an entire zone (adjusts all speakers proportionally).

    Args:
        zone_id: Zone ID (get from list_zones).
        level: Target average volume level from 0 to 100.
    """
    async with _client() as client:
        r = await client.post(
            "/api/v1/volume/master",
            json={"zone_id": zone_id, "level": level},
        )
        r.raise_for_status()
        return r.json()


# --- Zones ---


@mcp.tool()
async def list_zones() -> dict:
    """List all available zones and which zone is currently selected."""
    async with _client() as client:
        r = await client.get("/api/v1/zones")
        r.raise_for_status()
        return r.json()


@mcp.tool()
async def select_zone(zone_id: str) -> dict:
    """Select a zone as the active playback target.

    Args:
        zone_id: The zone ID to select (from list_zones).
    """
    async with _client() as client:
        r = await client.post("/api/v1/zones/select", json={"zone_id": zone_id})
        r.raise_for_status()
        return r.json()


@mcp.tool()
async def get_zone_speakers(zone_id: str) -> dict:
    """Get the speakers in a zone with their current volumes.

    Args:
        zone_id: The zone ID (from list_zones).
    """
    async with _client() as client:
        r = await client.get(f"/api/v1/zones/{zone_id}/speakers")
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
async def add_to_queue(
    uri: str | None = None, uris: list[str] | None = None
) -> dict:
    """Add one or more tracks to the playback queue.

    Args:
        uri: Single track URI to add (from search or playlist results).
        uris: List of track URIs to add multiple tracks at once.
    """
    body = {}
    if uris:
        body["uris"] = uris
    elif uri:
        body["uri"] = uri
    async with _client() as client:
        r = await client.post("/api/v1/queue/add", json=body)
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
async def get_health() -> dict:
    """Quick health check — returns ok if the server is running."""
    async with _client() as client:
        r = await client.get("/api/v1/health")
        r.raise_for_status()
        return r.json()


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
