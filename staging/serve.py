from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from io import BytesIO
from build import render, DOCS, stylesheet

class Stage(SimpleHTTPRequestHandler):
    def __init__(self, *args):
        super().__init__(*args, directory=str(DOCS))

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Robots-Tag', 'noindex, nofollow')
        self.send_header('Content-Security-Policy', "form-action 'none'")
        super().end_headers()

    def send_head(self):
        if self.path.split("?")[0] == "/assets/css/stage.css":
            data = stylesheet().encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/css")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            return BytesIO(data)
        path = Path(self.translate_path(self.path))
        if path.is_dir() and self.path.split('?')[0].endswith('/'):
            path /= 'index.html'
        if path.suffix != '.html' or not path.is_file():
            return super().send_head()
        html = render(path)
        data = html.encode()
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        return BytesIO(data)

ThreadingHTTPServer(('0.0.0.0', 8765), Stage).serve_forever()
