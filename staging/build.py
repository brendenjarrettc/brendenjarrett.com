"""Build an isolated copy of the site for the Netlify staging branch."""
from archive import page as decorate
from design import layout, stylesheet
from orbital import build_console
from pathlib import Path
import re
import shutil

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent / "docs"
OUTPUT = HERE / "dist"


def render(path):
    if path == DOCS / 'index.html':
        path = path.parent.parent / 'staging/index.html'
    html = path.read_text()
    html = re.sub(r'<script async src="https://www.googletagmanager.com/[^"]+"></script>\s*<script>.*?</script>', '', html, flags=re.S)
    html = re.sub(r'action="https://formspree.io/[^"]+"', 'action="/YOUR_FORM_ID"', html)
    html = html.replace('<title>', '<title>[Staging] ').replace('<form class="contact-form"', '<p>Staging · Message delivery disabled.</p><form class="contact-form"')
    if "googletagmanager.com" in html or "formspree.io" in html:
        raise ValueError(f"Production integration still present in {path}")
    route = path.relative_to(DOCS).as_posix() if path.is_relative_to(DOCS) else "index.html"
    return decorate(layout(html, route), route)


def build():
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    shutil.copytree(DOCS, OUTPUT, ignore=shutil.ignore_patterns("CNAME", ".nojekyll"))
    for page in DOCS.rglob("*.html"):
        (OUTPUT / page.relative_to(DOCS)).write_text(render(page))
    (OUTPUT / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
    (OUTPUT / "assets/css/stage.css").write_text(stylesheet())
    shutil.copytree(HERE / "tape", OUTPUT / "tape")
    player = OUTPUT / "assets/js/player.js"
    player.write_text(player.read_text().replace('>LISTEN<', '>Open player<').replace('location.href = current;', "sessionStorage.setItem('returnFocus','yes'); location.href = current;"))
    build_console(OUTPUT)


if __name__ == "__main__":
    build()
