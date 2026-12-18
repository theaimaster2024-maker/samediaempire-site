#!/usr/bin/env python3
"""Publish blog posts whose date has come.

Each folder in _scheduled/ holds meta.json, body.html and cover.jpg.
On or after meta["publish_on"] (Dhaka date) this script:
  - writes blog/<slug>.html from the body,
  - copies the cover to img/cover-<slug>.jpg,
  - adds a card to blog.html and to the home page (home keeps the 2 newest),
  - adds the post to sitemap.xml,
  - deletes the folder from _scheduled/.
Run with --force-all to publish everything now (for testing on a copy).
"""
import datetime as dt, html, json, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://samediaempire.com'
TODAY = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=6)).date()


def human(d):
    return f"{d.day} {d.strftime('%B %Y')}"


def card(m, d, prefix=''):
    e = html.escape
    return f'''  <a class="glass note has-cover" href="{prefix}blog/{m["slug"]}.html">
    <img class="cover" src="{prefix}img/cover-{m["slug"]}.jpg" alt="" width="1200" height="630" loading="lazy">
    <time datetime="{d.isoformat()}">{human(d)}</time>
    <div>
      <h3>{e(m["title"])}</h3>
      <p>{e(m["summary"])}</p>
    </div>
  </a>
'''


def page(m, d, body):
    e = html.escape
    url = f'{SITE}/blog/{m["slug"]}.html'
    img = f'{SITE}/img/cover-{m["slug"]}.jpg'
    ld = json.dumps({"@context": "https://schema.org", "@type": "BlogPosting", "headline": m["title"], "datePublished": d.isoformat(),
                     "author": {"@type": "Person", "name": m.get("author", "Shakil Ahmed")},
                     "publisher": {"@type": "Organization", "name": "SA Media Empire", "url": SITE + "/"},
                     "image": img, "mainEntityOfPage": url}, ensure_ascii=False)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(m["title"])} | SA Media Empire</title>
<meta name="description" content="{e(m["description"])}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="article">
<meta property="og:site_name" content="SA Media Empire">
<meta property="og:title" content="{e(m["title"])}">
<meta property="og:description" content="{e(m["description"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{ld}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,500;9..144,600&family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../site.css?v=7">
</head>
<body>
<div class="field" aria-hidden="true"><i></i><i></i><i></i><i></i></div>

<header class="wrap bar">
  <div class="glass">
    <a class="brand" href="../index.html" aria-label="SA Media Empire, home"><img class="mark" src="../logo.svg" alt="" width="38" height="38"><b>SA Media Empire</b></a>
    <nav aria-label="Main">
      <a class="opt" href="../index.html#build">What we build</a>
      <a class="opt" href="../index.html#get">What you get</a>
      <a class="opt" href="../blog.html" aria-current="page">Blog</a>
      <a class="cta" href="../index.html#contact">Contact</a>
    </nav>
  </div>
</header>

<main class="wrap">
<article class="glass post">
  <p class="meta"><time datetime="{d.isoformat()}">{human(d)}</time>, by {e(m.get("author", "Shakil Ahmed"))}</p>
  <h1>{e(m["title"])}</h1>
  <figure><img src="../img/cover-{m["slug"]}.jpg" alt="" width="1200" height="630"></figure>

{body.rstrip()}
  <a class="back" href="../blog.html">All posts</a>
</article>

<section class="glass post comments" id="comments" data-slug="{m["slug"]}">
  <h2>Comments <span class="c-count"></span></h2>
  <div class="c-list"></div>
  <form class="c-form" novalidate>
    <label><span>Your name</span><input name="name" maxlength="60" autocomplete="name" required></label>
    <label><span>Comment</span><textarea name="body" rows="4" maxlength="2000" required></textarea></label>
    <label class="hp" aria-hidden="true">Website<input name="website" tabindex="-1" autocomplete="off"></label>
    <div class="c-actions"><button class="btn btn-primary" type="submit">Post comment</button><span class="c-note">Comments appear after we read them. Please don't share passwords or payment details.</span></div>
  </form>
</section>
</main>

<footer class="wrap">
  <span>© {d.year} SA Media Empire</span>
  <span class="socials"><a class="soc fb" href="https://www.facebook.com/FreelancerShakil88" rel="me noopener" target="_blank" aria-label="Facebook" title="Facebook"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9.101 23.691v-7.98H6.627v-3.667h2.474v-1.58c0-4.085 1.848-5.978 5.858-5.978.401 0 .955.042 1.468.103a8.68 8.68 0 0 1 1.141.195v3.325a8.623 8.623 0 0 0-.653-.036 26.805 26.805 0 0 0-.733-.009c-.707 0-1.259.096-1.675.309a1.686 1.686 0 0 0-.679.622c-.258.42-.374.995-.374 1.752v1.297h3.919l-.386 2.103-.287 1.564h-3.246v8.245C19.396 23.238 24 18.179 24 12.044c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.628 3.874 10.35 9.101 11.647Z"/></svg></a><a class="soc x" href="https://x.com/TheEditorShakil" rel="me noopener" target="_blank" aria-label="X" title="X"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.638 7.584H.474l8.6-9.83L0 1.154h7.594l5.243 6.932ZM17.61 20.644h2.039L6.486 3.24H4.298Z"/></svg></a></span>
  <a href="../index.html">Home</a>
</footer>
<script src="../comments.js?v=1" defer></script>
<script src="../stats.js?v=1" defer></script>
</body>
</html>
'''


def publish(folder):
    m = json.loads((folder / 'meta.json').read_text())
    d = dt.date.fromisoformat(m['publish_on'])
    slug = m['slug']
    assert re.fullmatch(r'[a-z0-9-]{3,80}', slug), slug
    (ROOT / 'blog' / f'{slug}.html').write_text(page(m, d, (folder / 'body.html').read_text()))
    shutil.copyfile(folder / 'cover.jpg', ROOT / 'img' / f'cover-{slug}.jpg')

    blog = (ROOT / 'blog.html').read_text()
    if f'blog/{slug}.html' not in blog:
        blog = blog.replace('<section><div class="wrap">\n', '<section><div class="wrap">\n' + card(m, d), 1)
        (ROOT / 'blog.html').write_text(blog)

    home = (ROOT / 'index.html').read_text()
    if f'blog/{slug}.html' not in home:
        marker = 'written down for other owners and buyers.</p>\n'
        start = home.index('<section id="blog"')
        at = home.index(marker, start) + len(marker)
        home = home[:at] + card(m, d) + home[at:]
        end = home.index('<a class="more" href="blog.html">', at)
        cards = re.findall(r'  <a class="glass note[\s\S]*?</a>\n', home[at:end])
        if len(cards) > 2:
            home = home[:at] + ''.join(cards[:2]) + home[end:]
        (ROOT / 'index.html').write_text(home)

    sm = (ROOT / 'sitemap.xml').read_text()
    if f'/blog/{slug}.html' not in sm:
        sm = sm.replace('</urlset>', f'  <url><loc>{SITE}/blog/{slug}.html</loc><lastmod>{d.isoformat()}</lastmod></url>\n</urlset>')
        sm = re.sub(r'(<loc>https://samediaempire.com/blog.html</loc><lastmod>)[\d-]+', r'\g<1>' + d.isoformat(), sm)
        sm = re.sub(r'(<loc>https://samediaempire.com/</loc><lastmod>)[\d-]+', r'\g<1>' + d.isoformat(), sm)
        (ROOT / 'sitemap.xml').write_text(sm)

    shutil.rmtree(folder)
    print(f'published {slug} ({d})')


def main():
    force = '--force-all' in sys.argv
    sched = ROOT / '_scheduled'
    done = 0
    for folder in sorted(p for p in sched.iterdir() if p.is_dir()) if sched.exists() else []:
        m = json.loads((folder / 'meta.json').read_text())
        if force or dt.date.fromisoformat(m['publish_on']) <= TODAY:
            publish(folder)
            done += 1
    print(f'{done} post(s) published, today is {TODAY}')


if __name__ == '__main__':
    main()
