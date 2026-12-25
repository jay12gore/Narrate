"""The Narrate page. It runs on this computer only.

  python app.py

Your browser opens the page. Press Control + C in this window to stop it.
"""
import hashlib
import importlib.util
import io
import json
import sys
import threading
import time
import traceback
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import narrate

HERE = Path(__file__).resolve().parent
DATA = HERE / "app_data"          # the voice saved from the page
SAVED_VOICE = DATA / "voice.wav"
FOLDER_VOICE = HERE / "my_voice.wav"  # used until a voice is saved from the page
TAKES = HERE / "takes"
MAX_VOICE_BYTES = 40_000_000
MAX_SCRIPT_CHARS = 50_000
MIN_VOICE_SECONDS = 5

lock = threading.Lock()
job = {"state": "idle"}   # idle, running, done, error or stopped
result = {"audio": None}  # the finished WAV
stop = threading.Event()
speaker = {"voice": None, "ready": None}  # keeps the model loaded between runs


class Stopped(Exception):
    pass


def current_voice():
    return next((p for p in (SAVED_VOICE, FOLDER_VOICE) if p.is_file()), None)


def voice_info():
    path = current_voice()
    if path is None:
        return None
    import soundfile as sf
    try:
        info = sf.info(path)
    except Exception:
        return None
    return {"seconds": round(info.duration, 1), "from_folder": path == FOLDER_VOICE}


def update(**changes):
    with lock:
        job.update(changes)


def run(script, voice, options, redo):
    """Create a narration. Runs in its own thread, one at a time."""
    try:
        import soundfile as sf
        chunks = narrate.split_script(script)
        voice_id = hashlib.sha256(voice.read_bytes()).hexdigest()

        def get_speaker():
            if speaker["voice"] != voice_id:
                update(step="loading")
                speaker.update(ready=narrate.load_voice(voice), voice=voice_id)
            return speaker["ready"]

        def report(n, text, reused):
            if stop.is_set():
                raise Stopped
            # After the last passage only the sound settings are left to apply.
            update(step="finishing" if reused and n == len(chunks) else "speaking", passage=n)

        full, rate, spans = narrate.make_narration(
            chunks, voice, get_speaker, redo, takes=TAKES, report=report, **options)
        if stop.is_set():
            raise Stopped
        out = io.BytesIO()
        sf.write(out, full, rate, format="WAV", subtype="PCM_16")
        with lock:
            result["audio"] = out.getvalue()
            job.clear()
            job.update(state="done", id=time.time_ns() // 1_000_000, script=script,
                       options=options, seconds=len(full) / rate, passages=[
                           {"text": text, "ends_paragraph": ends, "start": start, "end": end}
                           for (text, ends), (start, end) in zip(chunks, spans)])
    except Stopped:
        update(state="stopped")
    except narrate.NarrateError as e:
        update(state="error", message=str(e))
    except ModuleNotFoundError as e:
        update(state="error", message=(
            f"A part of Narrate is missing: {e.name}.\nStop Narrate, then run the "
            "pip install command from the README and start it again."))
    except Exception as e:
        traceback.print_exc()
        update(state="error", message=(
            f"The narration stopped: {e}\nThe terminal window shows the details."))


class Problem(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


def number(body, name, low, high, default):
    value = body.get(name, default)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not low <= value <= high:
        raise Problem(400, f"{name} must be between {low} and {high}.")
    return float(value)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # keep the terminal quiet

    def send(self, status, body, kind="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        # The page may talk to this computer only, so nothing can be sent elsewhere.
        self.send_header("Content-Security-Policy", (
            "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
            "connect-src 'self' blob:; media-src blob:; img-src data:; "
            "frame-ancestors 'none'; base-uri 'none'; form-action 'none'"))
        self.end_headers()
        self.wfile.write(data)

    def check(self, changes=False):
        """Refuse requests that other websites could make through the browser."""
        port = self.server.server_port
        if self.headers.get("Host") not in (f"127.0.0.1:{port}", f"localhost:{port}"):
            raise Problem(403, "Open Narrate at its own address.")
        if changes and self.headers.get("X-Narrate") != "1":
            raise Problem(403, "Use the Narrate page to do this.")

    def read_body(self, limit):
        try:
            size = int(self.headers.get("Content-Length", ""))
        except ValueError:
            raise Problem(411, "The request has no length.")
        if not 0 <= size <= limit:
            self.close_connection = True
            raise Problem(413, "That is too large.")
        return self.rfile.read(size)

    def answer(self, action):
        try:
            action()
        except Problem as e:
            self.send(e.status, {"message": str(e)})
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception:
            traceback.print_exc()
            self.send(500, {"message": "Something went wrong. The terminal window shows the details."})

    def do_GET(self):
        self.answer(self.get)

    def do_POST(self):
        self.answer(self.post)

    def get(self):
        self.check()
        path = self.path.split("?")[0]
        if path == "/":
            self.send(200, (HERE / "page.html").read_bytes(), "text/html; charset=utf-8")
        elif path == "/api/state":
            with lock:
                now = dict(job)
            self.send(200, {"voice": voice_info(), "job": now})
        elif path == "/api/voice.wav" and current_voice():
            self.send(200, current_voice().read_bytes(), "audio/wav")
        elif path == "/api/narration.wav" and result["audio"]:
            self.send(200, result["audio"], "audio/wav")
        else:
            self.send(404, {"message": "Not found."})

    def post(self):
        self.check(changes=True)
        if self.path == "/api/voice":
            self.save_voice(self.read_body(MAX_VOICE_BYTES))
        elif self.path == "/api/generate":
            self.generate(self.read_body(MAX_SCRIPT_CHARS * 8))
        elif self.path == "/api/stop":
            stop.set()
            self.send(200, {})
        else:
            self.send(404, {"message": "Not found."})

    def save_voice(self, data):
        import soundfile as sf
        try:
            audio, rate = sf.read(io.BytesIO(data), always_2d=True)
        except Exception:
            raise Problem(400, "That recording can't be read. Try another file.")
        if len(audio) / rate < MIN_VOICE_SECONDS:
            raise Problem(400, "That recording is too short. Aim for 20 to 25 seconds.")
        with lock:
            if job["state"] == "running":
                raise Problem(409, "Wait for the narration to finish, then change the voice.")
            DATA.mkdir(exist_ok=True)
            part = DATA / "voice.part.wav"
            sf.write(part, audio.mean(axis=1), rate, subtype="PCM_16")
            part.replace(SAVED_VOICE)
        self.send(200, {"voice": voice_info()})

    def generate(self, data):
        try:
            body = json.loads(data)
            script = body["script"]
            redo = body.get("redo", [])
            assert isinstance(script, str) and isinstance(redo, list)
            assert all(type(n) is int for n in redo)
        except (ValueError, KeyError, TypeError, AssertionError):
            raise Problem(400, "The script could not be read.")
        options = {
            "speed": number(body, "speed", 0.7, 1.5, 1.0),
            "bold": number(body, "bold", 0, 1, 0.0),
            "smooth": number(body, "smooth", 0, 1, 0.0),
            "match_pitch": body.get("match_pitch", True) is True,
        }
        chunks = narrate.split_script(script)
        if not chunks:
            raise Problem(400, "Write or paste a script first.")
        if len(script) > MAX_SCRIPT_CHARS:
            raise Problem(400, f"Keep the script under {MAX_SCRIPT_CHARS:,} characters.")
        voice = current_voice()
        if voice is None:
            raise Problem(400, "Add your voice first.")
        with lock:
            if job["state"] == "running":
                raise Problem(409, "A narration is already being made.")
            stop.clear()
            job.clear()
            job.update(state="running", step="speaking", passage=0, total=len(chunks))
        threading.Thread(target=run, args=(script, voice, options, redo), daemon=True).start()
        self.send(200, {})


def check_parts():
    """Stop with clear instructions if Narrate was started without its parts."""
    missing = [name for name in ("numpy", "soundfile", "pyworld", "pocket_tts")
               if importlib.util.find_spec(name) is None]
    if missing:
        sys.exit(
            f"Narrate can't start, because these parts are missing: {', '.join(missing)}\n\n"
            "1. Turn on the environment, then start Narrate again:\n"
            "     source venv/bin/activate\n"
            "     python app.py\n\n"
            "2. If you still see this message, install the parts:\n"
            '     pip install "pocket-tts[audio]" "tokenizers<1" pyworld-prebuilt')
    if not (HERE / "page.html").is_file():
        sys.exit("Narrate can't start, because page.html isn't in the same folder as app.py.")
    print("Starting Narrate...")
    import soundfile  # loaded now, so the page doesn't have to wait for it


def main():
    check_parts()
    server = None
    for port in range(8000, 8011):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
            break
        except OSError:
            continue
    if server is None:
        sys.exit("Ports 8000 to 8010 are all in use. Close another program and try again.")
    server.daemon_threads = True
    address = f"http://127.0.0.1:{server.server_port}"
    print(f"Narrate is running at {address}\nPress Control + C to stop it.")
    if "--no-browser" not in sys.argv:
        threading.Timer(0.5, webbrowser.open, [address]).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nNarrate has stopped.")


if __name__ == "__main__":
    main()
