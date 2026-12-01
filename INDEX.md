# Índice de documentación

- [README.md](README.md): instalación, configuración, uso y comportamiento de
  Spotify.
- [QUICKSTART.md](QUICKSTART.md): puesta en marcha y primer comando `add`.
- [ARCHITECTURE.md](ARCHITECTURE.md): componentes, flujo de sincronización y
  resiliencia.
- [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md): estado funcional actual.
- [DELIVERABLES.md](DELIVERABLES.md): funcionalidades entregadas y verificación.

La interfaz web local se inicia con `setlistify-web` y queda disponible en
`http://127.0.0.1:8888`.

Para empezar:

```powershell
python -m uv sync --extra dev
Copy-Item .env.example .env
setlistify-web
```

Después abre `http://127.0.0.1:8888`, conecta Spotify y elige una playlist
desde **Gestionar playlists**.
