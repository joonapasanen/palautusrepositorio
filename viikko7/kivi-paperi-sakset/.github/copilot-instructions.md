# Copilot instructions

## Instructions

- Reuse existing code as much as possible
- Do not change game logic unless the user explicitly requests a gameplay change.

## Project commands

- This is a `uv` Python project. It uses Python 3.14 (`.python-version`) and has no runtime dependencies.
- From this directory, synchronize the environment with `uv sync`.
- Run the game with `uv run python src/index.py`.
- Run the web interface with `uv run python src/web.py`, then open `http://127.0.0.1:8000`.
- Run the Robot Framework browser suite with `uv run robotcode robot tests/`; each suite starts and stops the web server.
- Discover test names with `uv run robotcode discover tests tests/`, then run one by long name with `uv run robotcode robot tests/ -bl "<long name>"`.
- Check Robot Framework files with `uv run robotcode analyze code tests/`.
- There is no separate build script or linter configuration.

## Architecture

- `src/index.py` is the executable entry point. It presents the mode menu and stops on any choice other than `a`, `b`, or `c`.
- `src/luo_peli.py` is the game factory. It maps menu letters to concrete game classes.
- `src/kps.py` contains `KiviPaperiSakset`, the shared round loop and base move-validation behavior. Subclasses only provide `_toisen_siirto`.
- `src/kps_pelaaja_vs_pelaaja.py`, `src/kps_tekoaly.py`, and `src/kps_parempi_tekoaly.py` implement the three playable modes.
- `src/tuomari.py` owns score and draw accounting.
- A match ends when a player has at least three wins and leads by two or more; keep console and web behavior aligned through `Tuomari`.
- `src/tekoaly.py` implements the cycling AI. `src/tekoaly_parannettu.py` implements the bounded-memory AI used by the improved mode.

## Code conventions

- Run modules with `uv run python src/index.py`; source modules are imported by bare module name, so keep the `src` directory on the Python import path when adding entry points or tooling.
- Valid moves are the Finnish short names `"k"`, `"p"`, and `"s"`. Preserve this interface because input prompts and `Tuomari` logic rely on it.
- Add a new game mode by mapping its menu letter in `luo_peli.vastustaja` and implementing a `KiviPaperiSakset` subclass whose `_toisen_siirto` method returns a move.
- The improved AI receives the player's move through `aseta_siirto` after it chooses its own move; preserve this call order if changing AI integration.
- `TekoalyParannettu`'s `_muisti` is a bounded list and `_vapaa_muisti_indeksi` is its next write index. Keep new memory behavior consistent with those two fields.
- The browser stores completed match history in `localStorage`; keep stored match records and the history panel in sync when changing that feature.
