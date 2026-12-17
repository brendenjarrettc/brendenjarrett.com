import re
from html import escape
from pathlib import Path

BC = 'https://brendenjarrett.bandcamp.com'
YT = 'https://www.youtube.com'
FOLLOW = f'<a href="{YT}/@brendenjarrett">Follow on YouTube ↗</a>'
NAV = [('music','Music'),('videos','Videos'),('articles','Articles'),('contact','Hire me'),('about','About')]


def page(html, route):
    if route.startswith(('listen/', 'p/')):
        return html
    folder = route.split('/')[0]
    links = ''
    for i, (slug, name) in enumerate(NAV, 1):
        current = ' aria-current="page"' if slug == folder else ''
        links += f'<li><a href="/{slug}/"{current}><span>[{i}] </span>{name}</a></li>'
    header = f'''<nav class="site-nav" aria-label="Main">
    <a class="brand" href="/"><span class="nav-logo"></span>Brenden Jarrett</a>
    <ul>{links}</ul><button id="motion" aria-pressed="false">FX OFF</button></nav>
    <div class="corridor" aria-hidden="true"><canvas></canvas></div>'''
    html = re.sub(r'<nav class="site-nav".*?</nav>',header,html,count=1,flags=re.S)
    html = re.sub(r'<footer class="site-footer">.*?</footer>',f'''<footer class="site-footer">
    Brenden Jarrett · Game audio composer &amp; sound designer<br>{FOLLOW} &nbsp; <a href="/contact/#usage">Use my music →</a></footer>''',html)
    html = html.replace('</body>', '''<dialog id="screen"><button id="close">Close ×</button>
    <div id="movie"></div><a id="direct">Watch on YouTube ↗</a> &nbsp; '''+FOLLOW+'''</dialog>
    <script src="/tape/archive.js" defer></script></body>''')
    html = html.replace('class="gif-video" autoplay muted loop', 'class="gif-video" controls muted')
    if route == 'music/index.html':
        html = html.replace('Six releases of ambient electronic music and IDM.', '<a href="#albums-title">Albums ↓</a> &nbsp;').replace('Skip to game audio','Game audio reel')
        html = html.replace('<iframe src="https://play.reelcrafter','<iframe loading="lazy" src="https://play.reelcrafter')
    if route.startswith('music/') and route.count('/') == 2:
        slug = route.split('/')[1]
        dest = {'grandpas-clothes-ep':'grandpas-clothes','tomorrow-is-only-a-dream-away':'tomorrow-is-only-a-dream-away-2'}.get(slug,slug)
        html = html.replace('Open album player</a>',f'Open player</a> &nbsp; <a href="{BC}/album/{dest}">Hear on Bandcamp ↗</a>')
        if slug == 'quailentime':
            tracks = re.findall(r'"position":\s*\d+,\s*"item":\s*\{[^}]*?"name":\s*"([^"]+)"',html)
            if len(tracks)!=11:
                raise ValueError('Check track metadata')
            listing = ''.join(f'<li><a href="{BC}/track/{title.lower().replace(" ","-")}">{escape(title)}</a></li>' for title in tracks)
            html = html.replace('<article class="album">', f'''<section class="feature">
            <div><div class="stamp">Quailentime / Track 08</div><h2>Olympus Mons</h2>
            <p>A survivor follows a memory toward a derelict ship.</p>
            <a href="{BC}/album/quailentime">Hear the album ↗</a> · <a href="{YT}/watch?v=8DyI5l0mcwQ">YouTube ↗</a>
            <p>Up next · <a href="{BC}/track/closing-the-shuttle-doors">Closing the Shuttle Doors</a></p>
            {FOLLOW}</div><button data-film="8DyI5l0mcwQ" class="poster"><img src="https://i.ytimg.com/vi/8DyI5l0mcwQ/hq720.jpg" alt="" onerror="this.hidden=true"><span>▶ Watch · 2:17</span></button></section>
            <article class="album">''').replace('</article>',f'</article><h2>Tracklist</h2><ol class="tracks">{listing}</ol>')
    if route == 'contact/index.html':
        html = html.replace('Contact me by filling the form below','<a href="/music/#reel">Hear my game audio reel →</a>').replace('<div class="contact-detail">','''<div class="contact-detail"><section id="usage"><h2>Using a track in a video?</h2>
        <p>Please ask for permission before publishing. Include the track, excerpt timestamps, channel link, monetization plans and deadline. A request alone does not grant permission.</p>
        <a href="/contact/#message" id="brief">Prepare a request ↑</a></section>''')
    if 'going-outside' in route:
        html = html.replace('<a class="back-top"', '<h2>Listen to the room</h2><p>A synthetic knock, first dry and then filtered through a simulated empty corridor.</p><button class="primary" id="demo">Play both sounds</button> <span role="status" id="phase"></span><br><a class="back-top"')
    if 'how-skyrims' in route:
        html = html.replace('<a class="back-top"', '<p>When do you return to the same piece of music? <a href="/contact/">Tell me about it →</a></p><a class="back-top"')
    return html
