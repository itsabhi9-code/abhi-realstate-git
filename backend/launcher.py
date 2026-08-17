"""Entry point for the packaged .exe build (see build_exe.ps1).

Sets sane default environment variables, starts the API (which also serves
the built frontend from frontend_dist/ when bundled -- see app/main.py),
and opens the app in the default browser. Running `uvicorn app.main:app`
directly (the normal dev workflow) does not go through this file at all.
"""

import os
import sys
import threading
import webbrowser
from pathlib import Path

HOST = "127.0.0.1"
PORT = 8000


def _writable_base_dir() -> Path:
    """Directory next to the running .exe (or this script, when run from
    source) -- used for the SQLite cache file so it isn't written into the
    PyInstaller temp extraction folder."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def _set_default_env() -> None:
    from dotenv import load_dotenv

    base_dir = _writable_base_dir()

    # Explicit path -- PyInstaller's bundled/zipped code layout makes
    # python-dotenv's automatic file search unreliable, so point it
    # directly at an optional .env sitting next to the exe. This lets you
    # flip on live RentCast data later (RENTCAST_ENABLED=true,
    # RENTCAST_API_KEY=...) without rebuilding.
    load_dotenv(dotenv_path=base_dir / ".env")

    os.environ.setdefault("RENTCAST_ENABLED", "false")
    os.environ.setdefault("DATABASE_URL", f"sqlite:///{(base_dir / 'comps.db').as_posix()}")


def _open_browser_shortly() -> None:
    def _open():
        try:
            webbrowser.open(f"http://{HOST}:{PORT}")
        except Exception:
            pass  # Best-effort; the server is still usable without this.

    threading.Timer(1.0, _open).start()


def main() -> None:
    _set_default_env()

    import uvicorn

    from app.main import app

    _open_browser_shortly()
    uvicorn.run(app, host=HOST, port=PORT, log_level="info")


if __name__ == "__main__":
    main()
