from src.setlistify.models import Setlist, Song
from src.setlistify.sync_service import SyncService


class FakeCache:
    def __init__(self):
        self.cached_songs = []
        self.history = None

    def get_song(self, artist, name):
        return None

    def cache_song(self, song):
        self.cached_songs.append(song)

    def add_artist(self, artist, song_count, setlist_id):
        self.history = (artist, song_count, setlist_id)


class FakeSpotify:
    def __init__(self):
        self.added_songs = []

    def search_track(self, name, artist):
        if name == "Missing":
            return None
        return Song(name=name, artist=artist, spotify_uri=f"spotify:track:{name}")

    def add_tracks_to_playlist(self, playlist_id, songs, skip_duplicates=True):
        self.added_songs = songs
        return 1, 1, [songs[1]]


def test_sync_service_searches_caches_and_summarizes_setlist():
    setlist = Setlist(
        artist_name="Test Artist",
        event_date="2026-08-29",
        venue_name="Test Venue",
        venue_city="Test City",
        setlist_id="setlist-id",
        setlist_url="https://example.test",
        songs=[Song("Found", "Test Artist"), Song("Missing", "Test Artist")],
    )
    spotify = FakeSpotify()
    cache = FakeCache()
    processed = []

    result = SyncService(spotify, cache, "playlist-id").sync_setlist(
        setlist, lambda: processed.append(True)
    )

    assert result.added == 1
    assert result.skipped == 1
    assert result.not_found == 1
    assert setlist.songs[0].spotify_uri == "spotify:track:Found"
    assert len(cache.cached_songs) == 1
    assert cache.history == ("Test Artist", 2, "setlist-id")
    assert len(processed) == 2
