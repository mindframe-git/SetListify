"""Local FastAPI web interface for Setlistify."""

import secrets
from pathlib import Path
from urllib.parse import quote

from fastapi import FastAPI, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

from .cache import Cache
from .config import Config
from .models import Setlist
from .setlistfm_client import SetlistFmClient
from .spotify_client import SpotifyClient, SpotifyRateLimitError
from .sync_service import SyncService
from .utils import parse_playlist_id


APP_DIRECTORY = Path(__file__).parent
templates = Jinja2Templates(directory=str(APP_DIRECTORY / "templates"))
templates.env.globals["urlencode"] = quote

app = FastAPI(title="SetListify", docs_url=None, redoc_url=None)
app.add_middleware(
    SessionMiddleware,
    # The fallback is for localhost development only. Deployment must configure
    # WEB_SESSION_SECRET with a long, random value.
    secret_key=Config.WEB_SESSION_SECRET or "setlistify-local-development-only",
    https_only=False,
)
app.mount("/static", StaticFiles(directory=str(APP_DIRECTORY / "static")), name="static")


def render(
    request: Request, template_name: str, status_code: int = 200, **context: object
):
    """Render a page with the common context."""
    return templates.TemplateResponse(
        request=request,
        name=template_name,
        context={
            "active_playlist": get_active_playlist(request),
            "web_session_secret_configured": bool(Config.WEB_SESSION_SECRET),
            **context,
        },
        status_code=status_code,
    )


def setlist_song_count(setlist: dict) -> str:
    """Return a count when setlist.fm includes songs in a search result."""
    sets = setlist.get("sets", {})
    groups = sets.get("set", []) if isinstance(sets, dict) else sets
    if not isinstance(groups, list):
        groups = [groups]

    count = 0
    for group in groups:
        if isinstance(group, dict):
            songs = group.get("song", [])
            count += len(songs) if isinstance(songs, list) else int(bool(songs))
    return str(count) if groups else "—"


def get_active_playlist(request: Request) -> dict | None:
    """Return the playlist selected in this browser session or the CLI default."""
    selected = request.session.get("active_playlist")
    if selected:
        return selected
    if Config.SPOTIFY_PLAYLIST_ID:
        return {"id": Config.SPOTIFY_PLAYLIST_ID, "name": "Playlist predeterminada"}
    return None


def playlist_is_writable(playlist: dict, user_id: str) -> bool:
    """Check whether a current user may add tracks to a playlist."""
    owner_id = playlist.get("owner", {}).get("id")
    return owner_id == user_id or bool(playlist.get("collaborative"))


def select_playlist(request: Request, playlist: dict) -> None:
    """Store the destination playlist in the signed browser session."""
    request.session["active_playlist"] = {
        "id": playlist["id"],
        "name": playlist.get("name") or "Playlist sin nombre",
    }


@app.get("/")
def home(request: Request):
    """Render the artist search form."""
    return render(request, "home.html")


@app.get("/playlists")
def playlists(request: Request, page: int = 1):
    """Show selectable Spotify playlists and playlist-management actions."""
    try:
        spotify = SpotifyClient()
        user = spotify.get_current_user()
        items, total_pages = spotify.get_current_user_playlists(max(page, 1))
        for item in items:
            item["can_modify"] = playlist_is_writable(item, user["id"])
            item["track_total"] = (item.get("items") or item.get("tracks") or {}).get(
                "total", 0
            )
        return render(
            request,
            "playlists.html",
            playlists=items,
            page=max(page, 1),
            total_pages=total_pages,
            pagination_url="/playlists",
        )
    except SpotifyRateLimitError as error:
        return render(request, "message.html", error=str(error), status_code=429)
    except Exception as error:
        return render(request, "message.html", error=f"No se pudieron cargar las playlists: {error}")


@app.post("/playlists/select")
def choose_playlist(request: Request, playlist_id: str = Form()):
    """Select an existing writable Spotify playlist as the current destination."""
    try:
        spotify = SpotifyClient()
        playlist = spotify.get_playlist(playlist_id)
        user = spotify.get_current_user()
        if not playlist_is_writable(playlist, user["id"]):
            return render(
                request,
                "message.html",
                error="No tienes permiso para añadir canciones a esta playlist.",
                status_code=403,
            )
        select_playlist(request, playlist)
        return RedirectResponse("/playlists", status_code=303)
    except Exception as error:
        return render(request, "message.html", error=f"No se pudo seleccionar la playlist: {error}")


@app.post("/playlists/create")
def create_playlist(
    request: Request,
    name: str = Form(),
    description: str = Form(""),
    public: bool = Form(False),
):
    """Create a playlist and immediately make it the active destination."""
    name = name.strip()
    if not name:
        return render(request, "playlists.html", error="El nombre es obligatorio.")
    try:
        playlist = SpotifyClient().create_playlist(name, description.strip(), public)
        select_playlist(request, playlist)
        return RedirectResponse("/playlists", status_code=303)
    except SpotifyRateLimitError as error:
        return render(request, "message.html", error=str(error), status_code=429)
    except Exception as error:
        return render(request, "message.html", error=f"No se pudo crear la playlist: {error}")


@app.post("/playlists/import")
def import_playlist(request: Request, playlist_reference: str = Form()):
    """Select a writable playlist pasted as an Spotify URL, URI, or ID."""
    playlist_id = parse_playlist_id(playlist_reference)
    if not playlist_id:
        return render(
            request,
            "message.html",
            error="Introduce una URL, URI o ID de playlist de Spotify válido.",
        )
    return choose_playlist(request, playlist_id)


@app.get("/artists")
def artist_results(request: Request, query: str, page: int = 1):
    """Show one paginated page of matching setlist.fm artists."""
    query = query.strip()
    if not query:
        return render(request, "home.html", error="Introduce el nombre de un artista.")

    artists, total_pages = SetlistFmClient().search_artists_page(query, max(1, page))
    return render(
        request,
        "artists.html",
        query=query,
        artists=artists,
        page=max(1, page),
        total_pages=total_pages,
    )


@app.get("/artists/{artist_mbid}/setlists")
def setlist_results(request: Request, artist_mbid: str, artist_name: str, page: int = 1):
    """Show one paginated page of setlists for a selected artist."""
    setlists, total_pages = SetlistFmClient().get_artist_setlists_page(
        artist_mbid, max(1, page)
    )
    return render(
        request,
        "setlists.html",
        artist_mbid=artist_mbid,
        artist_name=artist_name,
        setlists=setlists,
        page=max(1, page),
        total_pages=total_pages,
        setlist_song_count=setlist_song_count,
    )


@app.get("/setlists/{setlist_id}")
def setlist_detail(request: Request, setlist_id: str):
    """Show the selected setlist before it is added to Spotify."""
    setlist = SetlistFmClient().get_setlist(setlist_id)
    if not setlist:
        return render(request, "message.html", error="No se pudo cargar este setlist.")
    return render(request, "setlist_detail.html", setlist=setlist)


@app.post("/setlists/{setlist_id}/sync")
def sync_setlist(request: Request, setlist_id: str):
    """Synchronize one previously selected setlist with the configured playlist."""
    try:
        setlist: Setlist | None = SetlistFmClient().get_setlist(setlist_id)
        if not setlist:
            return render(request, "message.html", error="No se pudo cargar este setlist.")

        spotify = SpotifyClient()
        cache = Cache()
        active_playlist = get_active_playlist(request)
        if not active_playlist:
            return render(
                request,
                "message.html",
                error="Selecciona una playlist antes de sincronizar.",
            )
        result = SyncService(spotify, cache, active_playlist["id"]).sync_setlist(setlist)
        return render(request, "sync_result.html", result=result, setlist=setlist)
    except SpotifyRateLimitError as error:
        return render(request, "message.html", error=str(error), status_code=429)
    except Exception as error:
        return render(request, "message.html", error=f"No se pudo sincronizar: {error}")


@app.get("/auth/spotify")
def spotify_login(request: Request):
    """Start Spotify's OAuth authorization code flow."""
    if not Config.WEB_SESSION_SECRET:
        return render(
            request,
            "message.html",
            error="Configura WEB_SESSION_SECRET antes de autenticar desde la web.",
        )

    state = secrets.token_urlsafe(32)
    request.session["spotify_oauth_state"] = state
    return RedirectResponse(SpotifyClient().get_authorization_url(state))


@app.get("/callback")
@app.get("/auth/callback")
def spotify_callback(request: Request, code: str | None = None, state: str | None = None,
                     error: str | None = None):
    """Finish Spotify OAuth and save the token using Spotipy's cache handler."""
    if error:
        return render(request, "message.html", error=f"Spotify rechazó la autorización: {error}")
    expected_state = request.session.pop("spotify_oauth_state", None)
    if not code or not expected_state or not secrets.compare_digest(state or "", expected_state):
        return render(request, "message.html", error="La respuesta de autenticación no es válida.")

    try:
        SpotifyClient().complete_authorization(code)
    except Exception as auth_error:
        return render(request, "message.html", error=f"No se pudo autenticar Spotify: {auth_error}")
    return render(request, "message.html", success="Spotify conectado correctamente.")


def run() -> None:
    """Run Setlistify's local web server on the OAuth redirect port."""
    import uvicorn

    uvicorn.run("setlistify.web:app", host="127.0.0.1", port=8888)
