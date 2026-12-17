"""Shared staging layouts. Reuse content and interactive controls from docs."""
import re
from pathlib import Path

HERE = Path(__file__).parent


def layout(html, route):
    if route == 'index.html':
        return html
    if route.startswith('p/'):
        html = html.replace('https://brendenjarrett.com/articles/', '/articles/')
    html = re.sub(r'<link [^>]*(?:fonts\.googleapis|style\.css)[^>]*>', '', html)
    html = re.sub(r'<script src="/assets/js/(?:coords|games-bg|portrait-dither|fit-notes|to-top)\.js[^>]*></script>', '', html)
    html = re.sub(r'<video autoplay.*?</video>', '', html, flags=re.S)
    html = html.replace('</head>', '<link rel="stylesheet" href="/assets/css/stage.css"></head>')
    html = html.replace('<h1 class="sr-only">Videos', '<h1>Videos')
    if route == '404.html':
        html = html.replace('<main', '<nav class="site-nav"><a class="nav-logo" href="/" aria-label="Home"></a><a href="/">Home</a></nav><main')
        html = html.replace('RETURN TO TERMINAL', 'Return home →')
    if route == 'music/index.html':
        albums = re.search(r'<section class="albums".*?</section>', html, re.S).group()
        html = html.replace(albums, '').replace('<section class="reel"', albums + '\n<h2 id="reel">Game audio reel</h2><section class="reel"')
        html = re.sub(r'<p class="music-lede">.*?</p>', '<p>Six releases of ambient electronic music and IDM. <a href="#reel">Skip to game audio ↓</a></p>', html)
        html = html.replace('Music marketing', 'Release trailers')
    platforms = re.search(r'<ul class="platforms".*?</ul>', html, re.S)
    if platforms:
        html = html.replace(platforms.group(), '').replace('</main>', '<h2>Artist profiles</h2>'+platforms.group()+'</main>')
    if 'album-notes' in html:
        html = html.replace('<div class="rel-text album-notes">', f'''<div class="rel-text album-notes">
<a class="open-album" href="/listen/?p=/{route.removesuffix('index.html')}">▶ &nbsp; Open album player</a>''')
    if route == 'music/quailentime/index.html':
        html = html.replace('</article>', '<div class="films"><h2>Music videos</h2><a href="/videos/#olympus">08 / Olympus Mons ↗</a> &nbsp; <a href="/videos/#martian">03 / The Martian ↗</a></div></article>')
    html = html.replace('src="https://i.ytimg.com/', 'onerror="this.hidden=true" src="https://i.ytimg.com/')
    if route == 'videos/index.html':
        for title, slug in [('Olympus Mons','olympus'), ('The Martian','martian')]:
            html = html.replace(f'aria-label="Play: {title}"', f'id="{slug}" aria-label="Play: {title}"')
            html = html.replace(f'>{title}</p>', f'>{title}</p><a href="/music/quailentime/">Quailentime →</a>')
    return html


def stylesheet():
    original = (HERE.parent / 'docs/assets/css/style.css').read_text()
    def component(start, end):
        a = original.index(start)
        return original[a:original.index(end, a)]
    return '\n'.join([
        component('.lightbox {', '/* ---------- Articles background'),
        component('.bj-listen {', '/* Release cards:'),
        component('.vid { margin: 0;', '@media (max-width: 760px)'),
        (HERE / 'stage.css').read_text()
    ])
