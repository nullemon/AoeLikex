# A small web server for playing Legends of India from this folder (play.bat, play.command). Python's own (python -m http.server) lets only five requests wait,
# while the game asks for some 700 files at once: some were refused, and the game did not start. This one lets them all wait and keeps connections open.
import http.server, os, socket, sys, threading, webbrowser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TYPES = {'.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp', '.mp3': 'audio/mpeg', '.webm': 'video/webm', '.mp4': 'video/mp4', '.woff2': 'font/woff2', '.svg': 'image/svg+xml'}


class Files(http.server.SimpleHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    disable_nagle_algorithm = True
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, **TYPES}  # Windows may call a script plain text; then no browser runs it

    def __init__(self, *a): super().__init__(*a, directory=ROOT)
    def log_message(self, *a): pass
    def end_headers(self): self.send_header('Cache-Control', 'no-cache'); super().end_headers()

    def copyfile(self, source, out):
        try: super().copyfile(source, out)
        except (ConnectionError, TimeoutError): self.close_connection = True  # the page was closed or loaded again


class Server(http.server.ThreadingHTTPServer):
    request_queue_size = 512
    allow_reuse_address = os.name != 'nt'  # on Windows this would let two games share one door
    def handle_error(self, request, address): pass


class Server6(Server): address_family = socket.AF_INET6  # Windows tries this address of "localhost" first, and would lose time without it


def main():
    want = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    for port in range(want, want + 20):
        try: server = Server(('127.0.0.1', port), Files); break
        except OSError: continue
    else: sys.exit('No free port was found. Close other game windows and try again.')
    try: threading.Thread(target=Server6(('::1', port), Files).serve_forever, daemon=True).start()
    except OSError: pass
    page = f'http://localhost:{port}/'
    print(f'Legends of India is running at {page}\nKeep this window open while you play. Close it to stop.', flush=True)
    if 'quiet' not in sys.argv: threading.Timer(0.5, webbrowser.open, (page,)).start()
    try: server.serve_forever()
    except KeyboardInterrupt: pass


main()
