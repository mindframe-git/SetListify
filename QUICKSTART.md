# Guía rápida de Setlistify

## 1. Instala dependencias

```powershell
python -m uv sync --extra dev
.\.venv\Scripts\Activate.ps1
```

## 2. Configura `.env`

```powershell
Copy-Item .env.example .env
```

Edita `.env` con tus credenciales de Spotify y la clave de setlist.fm. Para
`SPOTIFY_PLAYLIST_ID`, copia el tramo final de una URL como:

```text
https://open.spotify.com/playlist/37i9dQZF1DXcBWIGoYBM5M
```

El valor sería `37i9dQZF1DXcBWIGoYBM5M`.

## 3. Configura la web y autentica Spotify

Para usar la interfaz web, añade estas variables a `.env`:

```dotenv
SPOTIFY_REDIRECT_URI=http://127.0.0.1:8888/auth/callback
WEB_SESSION_SECRET=un_valor_largo_y_aleatorio
```

Registra la misma Redirect URI en el panel de Spotify. Después inicia la
aplicación web:

```powershell
setlistify-web
```

Abre `http://127.0.0.1:8888` y pulsa **Conectar Spotify**.

## 4. Elige una playlist y añade un setlist

En **Gestionar playlists** puedes seleccionar una playlist propia o
colaborativa, crear una nueva o pegar una URL, URI o ID de Spotify. La playlist
seleccionada será el destino de las sincronizaciones de esa sesión.

Después busca un artista, elige una coincidencia y selecciona su setlist. La
vista previa muestra las canciones antes de añadirlas a Spotify.

## Comandos

```text
auth    Autentica Spotify mediante OAuth.
config  Comprueba las variables de configuración.
add     Selecciona artista y setlist, y añade sus canciones a la playlist.
stats   Muestra estadísticas de playlist e historial local.
setlistify-web  Inicia la interfaz web local en http://127.0.0.1:8888.
```

## Problemas frecuentes

- `Invalid base62 id`: `SPOTIFY_PLAYLIST_ID` no es el ID de una playlist.
- `Invalid limit` en Search: actualiza la aplicación; la búsqueda de Spotify
  acepta un máximo de 10 resultados.
- Una canción eliminada en la playlist no bloquea la sincronización: se ignora
  al comprobar duplicados.
- Si no hay coincidencias, revisa el nombre del artista en setlist.fm.
- Si Spotify no vuelve desde el navegador, verifica que la Redirect URI en el
  panel de Spotify coincide exactamente con `SPOTIFY_REDIRECT_URI`.
