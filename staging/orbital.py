"""Compile the independent /sci-fi/ route tree using the shared catalog."""
from pathlib import Path
import re
import shutil

SOURCE = Path(__file__).parent / 'orbit'
RECORDS = [
    ('Quailentime', 'quailentime', 2026),
    ('Grandpa’s Clothes EP', 'grandpas-clothes-ep', 2025),
    ('ACOLDAUS', 'acoldaus', 2024),
    ('Cleft', 'cleft', 2023),
    ('Effervescent', 'effervescent', 2022),
    ('Tomorrow Is Only a Dream Away', 'tomorrow-is-only-a-dream-away', 2018)
]


def build_console(root):
    out = root / 'sci-fi'
    shutil.copytree(SOURCE, out, ignore=shutil.ignore_patterns('main.html'))
    buttons = ''.join(
        f'<button data-path="/sci-fi/music/{slug}/" data-art="/assets/img/music/thumb/{slug.removesuffix("-ep")}.jpg">'
        f'<span>0{i}</span><strong>{name}</strong><time>{year}</time></button>'
        for i, (name, slug, year) in enumerate(RECORDS, 1))
    main = (SOURCE / 'main.html').read_text().replace('RECORDS', buttons)
    base, sep, _ = (root / 'assets/css/stage.css').read_text().partition('/* Tape deck */')
    assert sep
    (out / 'console.css').write_text(base + (SOURCE / 'console.css').read_text())
    _, sep, shared = (root / 'tape/archive.js').read_text().partition('const screenBox=')
    assert sep
    (out / 'controls.js').write_text((sep + shared).replace("split('/')[2]", "split('/')[3]").replace("querySelector('[data-film]')", "querySelector('.play, [data-film]')"))
    player = (root / 'assets/js/player.js').read_text().replace('/listen/', '/sci-fi/listen/')
    player = player.replace(r'/^\/music',r'/^\/sci-fi\/music')
    player = player.replace("sel.value = albumFor(location.pathname).id;",
                            "sel.value = albumFor(new URL(a.href).searchParams.get('p') || location.pathname).id;")
    player = re.sub(r'function safePath.*', """function safePath(p) {
    const target = new URL(p || '/sci-fi/', location.origin);
    return target.origin === location.origin && target.pathname.startsWith('/sci-fi/')
      && !target.pathname.startsWith('/sci-fi/listen') ? target.pathname + target.search + target.hash : '/sci-fi/';
  }""",player)
    (out / 'player.js').write_text(player)
    for src in root.rglob('*.html'):
        if out in src.parents:
            continue
        dest = out / src.relative_to(root)
        dest.parent.mkdir(exist_ok=True, parents=True)
        html = src.read_text()
        if src == root / 'index.html':
            html = re.sub('<main>.*?</main>', main, html, flags=re.S)
            html = html.replace('Brenden Jarrett — Olympus Mons','Brenden Jarrett — Audio terminal')
        html = re.sub(r'<button id="motion".*?</button>', '', html)
        html = re.sub(r'<div class="corridor".*?</div>', '', html)
        html = html.replace('/assets/css/stage.css','/sci-fi/console.css').replace('/tape/archive.js','/sci-fi/controls.js')
        html = html.replace('/assets/js/player.js','/sci-fi/player.js').replace('RETURN TO TERMINAL','Return home')
        html = html.replace('https://brendenjarrett.com/', '/')
        html = re.sub(r'''(["'=])/(?=music/|videos/|articles/|contact/|about/|listen/|["'])''', r'\1/sci-fi/', html)
        html = html.replace('href="/site.webmanifest"', 'href="/sci-fi/site.webmanifest"')
        dest.write_text(html)
    manifest = (root / 'site.webmanifest').read_text()
    (out / 'site.webmanifest').write_text(re.sub(r'"start_url"\s*:\s*"/"', '"start_url":"/sci-fi/"', manifest))
