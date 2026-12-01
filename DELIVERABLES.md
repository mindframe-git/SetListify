# Funcionalidades entregadas

## CLI y configuración

- [x] `auth`, `config`, `add` y `stats`.
- [x] Configuración por `.env` para Spotify y setlist.fm.
- [x] Caché local de token OAuth y base de datos SQLite.

## Selección desde setlist.fm

- [x] Búsqueda de artistas con menú paginado.
- [x] Selección explícita de artista cuando hay varias coincidencias.
- [x] Selección paginada de venues/setlists para el artista elegido.
- [x] Fecha, venue, ciudad, gira y número de canciones en el menú de setlists.

## Integración Spotify

- [x] Búsqueda de pistas con límite compatible con la API actual.
- [x] Filtros para preferir versiones de estudio y evitar álbumes en directo,
  tributos y covers.
- [x] Añadido de pistas por lotes y prevención de duplicados.
- [x] Manejo seguro de elementos de playlist eliminados o no disponibles.

## Interfaz web y gestión de playlists

- [x] Aplicación FastAPI local, iniciada mediante `setlistify-web`.
- [x] OAuth de Spotify con callback web y sesión firmada.
- [x] Búsqueda y selección web de artista y setlist paginados.
- [x] Vista previa de canciones y sincronización desde la web.
- [x] Selección de una playlist activa por sesión.
- [x] Creación de playlists privadas o públicas desde la web.
- [x] Importación de playlists existentes por URL, URI o ID.
- [x] Validación de permisos: solo playlists propias o colaborativas son
  destinos de sincronización.

## Calidad

- [x] Pruebas para caché, modelos, utilidades, selección paginada, gestión de
  playlists y cliente de Spotify.
- [x] Documentación de instalación, uso y arquitectura actualizada.
- [x] Suite verificada: 49 pruebas correctas.
