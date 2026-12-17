from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from build import build, OUTPUT

class Stage(SimpleHTTPRequestHandler):
    def __init__(self, *args):
        super().__init__(*args, directory=str(OUTPUT))

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Robots-Tag', 'noindex, nofollow')
        self.send_header('Content-Security-Policy', "form-action 'none'")
        super().end_headers()


build()
ThreadingHTTPServer(('0.0.0.0', 8765), Stage).serve_forever()
