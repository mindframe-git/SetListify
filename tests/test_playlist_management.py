from src.setlistify.web import playlist_is_writable


def test_playlist_is_writable_for_owner_or_collaborator():
    owner_playlist = {"owner": {"id": "user-id"}, "collaborative": False}
    collaborative_playlist = {"owner": {"id": "other-user"}, "collaborative": True}
    followed_playlist = {"owner": {"id": "other-user"}, "collaborative": False}

    assert playlist_is_writable(owner_playlist, "user-id") is True
    assert playlist_is_writable(collaborative_playlist, "user-id") is True
    assert playlist_is_writable(followed_playlist, "user-id") is False
