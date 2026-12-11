import json
import secrets
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from kps import onko_ok_siirto
from luo_peli import luo_peli
from tuomari import Tuomari


ROOT = Path(__file__).parent
MODES = {
    "a": ("Kaksinpeli", "Pelaaja 2"),
    "b": ("Tekoäly", "Tekoäly"),
    "c": ("Parannettu tekoäly", "Parannettu tekoäly"),
}
SESSIONS = {}


class GameSession:
    def __init__(self, mode):
        self.mode = mode
        self.game = luo_peli(mode)
        self.judge = Tuomari()
        self.rounds = 0
        self.history = []


class GameRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if urlsplit(self.path).path != "/":
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        page = (ROOT / "templates" / "index.html").read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(page)))
        self.end_headers()
        self.wfile.write(page)

    def do_POST(self):
        payload = self._read_payload()
        if payload is None:
            return

        path = urlsplit(self.path).path
        if path == "/api/game":
            self._new_game(payload)
        elif path == "/api/move":
            self._play_round(payload)
        else:
            self._send_json({"error": "Tuntematon osoite."}, HTTPStatus.NOT_FOUND)

    def _read_payload(self):
        try:
            length = int(self.headers.get("Content-Length", ""))
        except ValueError:
            self._send_json({"error": "Virheellinen pyyntö."}, HTTPStatus.BAD_REQUEST)
            return None

        if length < 0 or length > 4096:
            self._send_json({"error": "Pyyntö on liian suuri."}, HTTPStatus.BAD_REQUEST)
            return None

        try:
            payload = json.loads(self.rfile.read(length))
        except (json.JSONDecodeError, UnicodeDecodeError):
            self._send_json({"error": "Pyyntö ei sisältänyt kelvollista JSON-dataa."}, HTTPStatus.BAD_REQUEST)
            return None

        if not isinstance(payload, dict):
            self._send_json({"error": "Virheellinen pyyntö."}, HTTPStatus.BAD_REQUEST)
            return None
        return payload

    def _new_game(self, payload):
        mode = payload.get("mode")
        if not isinstance(mode, str) or mode not in MODES:
            self._send_json({"error": "Valitse kelvollinen pelimuoto."}, HTTPStatus.BAD_REQUEST)
            return

        session_id = secrets.token_urlsafe(24)
        session = GameSession(mode)
        SESSIONS[session_id] = session
        self._send_json(self._game_state(session_id, session))

    def _play_round(self, payload):
        session_id = payload.get("session_id")
        session = SESSIONS.get(session_id) if isinstance(session_id, str) else None
        if session is None:
            self._send_json({"error": "Peli-istuntoa ei löytynyt. Aloita uusi peli."}, HTTPStatus.NOT_FOUND)
            return

        if session.judge.onko_peli_paattynyt():
            self._send_json({"error": "Peli on päättynyt. Aloita uusi peli."}, HTTPStatus.CONFLICT)
            return

        player_move = payload.get("player_move")
        if not isinstance(player_move, str) or not onko_ok_siirto(player_move):
            self._send_json({"error": "Valitse kivi, paperi tai sakset."}, HTTPStatus.BAD_REQUEST)
            return

        if session.mode == "a":
            opponent_move = payload.get("opponent_move")
            if not isinstance(opponent_move, str) or not onko_ok_siirto(opponent_move):
                self._send_json({"error": "Toisen pelaajan siirto puuttuu tai on virheellinen."}, HTTPStatus.BAD_REQUEST)
                return
        else:
            opponent_move = session.game._toisen_siirto(player_move)

        judge = session.judge
        old_scores = (judge.ekan_pisteet, judge.tokan_pisteet, judge.tasapelit)
        judge.kirjaa_siirto(player_move, opponent_move)
        new_scores = (judge.ekan_pisteet, judge.tokan_pisteet, judge.tasapelit)
        if new_scores[2] > old_scores[2]:
            outcome = "draw"
        elif new_scores[0] > old_scores[0]:
            outcome = "win"
        else:
            outcome = "loss"

        session.rounds += 1
        session.history.append({
            "round": session.rounds,
            "player_move": player_move,
            "opponent_move": opponent_move,
            "outcome": outcome,
        })
        session.history = session.history[-20:]
        self._send_json(self._game_state(session_id, session))

    def _game_state(self, session_id, session):
        opponent_name = MODES[session.mode][1]
        judge = session.judge
        finished = judge.onko_peli_paattynyt()
        winner = None
        if finished:
            winner = "player" if judge.ekan_pisteet >= judge.VOITTOON_VAADITTAVAT_PISTEET else "opponent"
        return {
            "session_id": session_id,
            "mode": session.mode,
            "opponent_name": opponent_name,
            "finished": finished,
            "winner": winner,
            "scores": {
                "player": judge.ekan_pisteet,
                "opponent": judge.tokan_pisteet,
                "draws": judge.tasapelit,
            },
            "rounds": session.rounds,
            "history": session.history,
        }

    def _send_json(self, data, status=HTTPStatus.OK):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        print(f"{self.address_string()} - {format % args}")


def main():
    address = ("127.0.0.1", 8000)
    print(f"Avaa peli selaimessa: http://{address[0]}:{address[1]}")
    try:
        HTTPServer(address, GameRequestHandler).serve_forever()
    except KeyboardInterrupt:
        print("\nPalvelin pysäytetty.")


if __name__ == "__main__":
    main()
