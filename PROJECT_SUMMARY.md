# Estado actual del proyecto

Setlistify es una aplicación web local de Python —con CLI heredada— que
transforma un setlist elegido de setlist.fm en pistas de una playlist de
Spotify.

## Funcionalidad disponible

- OAuth de Spotify y validación de configuración.
- Búsqueda paginada de artistas de setlist.fm con selección explícita.
- Selección paginada de venues/setlists del artista elegido.
- Columna de número de canciones en la selección de setlists cuando la API lo
  proporciona.
- Búsqueda de canciones en Spotify, filtrado de resultados no deseados y caché
  SQLite.
- Prevención de duplicados y tolerancia a elementos de playlist eliminados o
  no disponibles.
- Estadísticas de playlist e historial de artistas.
- Interfaz web local para buscar, seleccionar y sincronizar setlists.
- Gestión web de playlists: seleccionar, crear e importar por URL/URI/ID.

## Comandos

| Comando | Estado |
|---|---|
| `auth` | Implementado |
| `config` | Implementado |
| `add "Artista"` | Implementado, con selección de artista y setlist |
| `stats` | Implementado |
| `setlistify-web` | Implementado para uso local |

## Verificación

Hay pruebas unitarias e integración bajo `tests/`, incluidas pruebas para la
selección paginada, gestión de playlists y entradas de playlist no disponibles.
La versión actual se verificó con 49 pruebas correctas. Para volver a
ejecutarlas: `python -m uv sync --extra dev` y `python -m pytest -q`.

## Límites conocidos

- El conteo del menú puede no estar disponible en algunos resúmenes de
  setlist.fm; se representa como `-`.
- La CLI conserva la selección interactiva por terminal, mientras que la web
  ofrece el mismo flujo mediante páginas y formularios.
