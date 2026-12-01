"""Application service for synchronizing one setlist to Spotify."""

from collections.abc import Callable
from typing import Optional

from .cache import Cache
from .models import Setlist, SyncResult
from .spotify_client import SpotifyClient


class SyncService:
    """Coordinates cache lookups, Spotify searches, and playlist updates."""

    def __init__(self, spotify: SpotifyClient, cache: Cache, playlist_id: str):
        self.spotify = spotify
        self.cache = cache
        self.playlist_id = playlist_id

    def sync_setlist(
        self,
        setlist: Setlist,
        on_song_processed: Optional[Callable[[], None]] = None,
    ) -> SyncResult:
        """Search the setlist songs and add the available tracks to Spotify."""
        not_found = 0

        for song in setlist.songs:
            cached = self.cache.get_song(song.artist, song.name)
            if cached:
                song.spotify_uri = cached.spotify_uri
                song.album = cached.album
                song.popularity = cached.popularity
            else:
                result = self.spotify.search_track(song.name, song.artist)
                if result:
                    song.spotify_uri = result.spotify_uri
                    song.album = result.album
                    song.popularity = result.popularity
                    self.cache.cache_song(song)
                else:
                    not_found += 1

            if on_song_processed:
                on_song_processed()

        added, skipped, unresolved_songs = self.spotify.add_tracks_to_playlist(
            self.playlist_id, setlist.songs, skip_duplicates=True
        )
        not_found = max(not_found, len(unresolved_songs))
        self.cache.add_artist(setlist.artist_name, setlist.song_count, setlist.setlist_id)

        return SyncResult(
            artist=setlist.artist_name,
            total_songs=setlist.song_count,
            added=added,
            skipped=skipped,
            not_found=not_found,
        )
